"""
Endpoints de certification FNE
Envoi à l'API DGI, génération PDF avec QR Code
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.client import Client
from app.models.facture import Facture
from app.models.log import Log
from app.schemas.facture import CertificationResponse, AvoirCreate
from app.api.dependencies import get_current_user
from app.core.fne_client import FNEClient
from app.core.payload_builder import PayloadBuilder
from app.core.pdf_generator import generate_pdf_for_facture
from app.core.security import decrypt_api_key
from loguru import logger

router = APIRouter()


@router.post("/certify/{facture_id}", response_model=CertificationResponse)
def certify_facture(
    facture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Certifie une facture auprès de l'API FNE DGI
    
    Processus:
    1. Vérifier que la facture existe et est en BROUILLON
    2. Vérifier que l'utilisateur a une API KEY FNE
    3. Construire le payload JSON conforme FNE
    4. Envoyer à l'API FNE
    5. Traiter la réponse
    6. Générer le PDF avec QR Code
    7. Mettre à jour la facture
    """
    # ==================== ÉTAPE 1 : VÉRIFICATIONS ====================
    
    # Récupérer la facture
    facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    # Vérifier le statut
    if facture.status == "CERTIFIÉE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cette facture est déjà certifiée"
        )
    
    if facture.status not in ["BROUILLON", "REJETÉE"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Impossible de certifier une facture avec le statut {facture.status}"
        )
    
    # Vérifier l'API KEY FNE
    if not current_user.api_key_fne:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vous devez configurer votre API KEY FNE dans les paramètres"
        )
    
    # Récupérer le client
    client = db.query(Client).filter(Client.id == facture.client_id).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client de la facture non trouvé"
        )
    
    # ==================== ÉTAPE 2 : CONSTRUCTION DU PAYLOAD ====================
    
    try:
        payload = PayloadBuilder.build_invoice_payload(facture, client)
        
        # Valider le payload
        is_valid, error_msg = PayloadBuilder.validate_payload(payload)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Payload invalide: {error_msg}"
            )
        
        # Sauvegarder le payload dans la facture pour audit
        facture.fne_request_json = payload
        
        logger.info(f"📤 Payload FNE construit pour facture {facture_id}")
    
    except Exception as e:
        logger.error(f"❌ Erreur construction payload: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la construction du payload: {str(e)}"
        )
    
    # ==================== ÉTAPE 3 : ENVOI À L'API FNE ====================
    
    # Déchiffrer l'API KEY
    try:
        api_key = decrypt_api_key(current_user.api_key_fne)
    except Exception as e:
        logger.error(f"❌ Erreur déchiffrement API KEY: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors du déchiffrement de l'API KEY"
        )
    
    # Créer le client FNE
    fne_client = FNEClient(api_key, current_user.fne_environment)
    
    # Mettre à jour le statut
    facture.status = "ENVOYÉE"
    facture.sent_to_fne_at = datetime.utcnow()
    db.commit()
    
    # Log
    log = Log(
        user_id=current_user.id,
        facture_id=facture.id,
        action="SEND_TO_FNE",
        status="INFO",
        message="Facture envoyée à l'API FNE",
        request_payload=payload
    )
    db.add(log)
    db.commit()
    
    # Envoyer à FNE
    try:
        response = fne_client.sign_invoice(payload)
        
        # Sauvegarder la réponse complète
        facture.fne_response_json = response
        
        logger.info(f"📥 Réponse FNE reçue: {response.get('success')}")
    
    except Exception as e:
        logger.error(f"❌ Erreur appel API FNE: {str(e)}")
        
        facture.status = "REJETÉE"
        facture.error_message = f"Erreur lors de la communication avec l'API FNE: {str(e)}"
        db.commit()
        
        # Log d'erreur
        log = Log(
            user_id=current_user.id,
            facture_id=facture.id,
            action="CERTIFICATION_ERROR",
            status="ERROR",
            message=str(e),
            response_payload={"error": str(e)}
        )
        db.add(log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la communication avec l'API FNE: {str(e)}"
        )
    
    finally:
        fne_client.close()
    
    # ==================== ÉTAPE 4 : TRAITER LA RÉPONSE ====================
    
    if not response.get('success'):
        # Certification échouée
        facture.status = "REJETÉE"
        facture.error_message = response.get('error', 'Erreur inconnue')
        facture.error_code = response.get('error_code', 'unknown')
        db.commit()
        
        # Log d'erreur
        log = Log(
            user_id=current_user.id,
            facture_id=facture.id,
            action="CERTIFICATION_ERROR",
            status="ERROR",
            message=response.get('error'),
            error_code=response.get('error_code'),
            response_payload=response
        )
        db.add(log)
        db.commit()
        
        logger.error(f"❌ Certification rejetée: {response.get('error')}")
        
        return {
            "success": False,
            "facture_id": facture_id,
            "fne_reference": None,
            "fne_token": None,
            "qr_code_url": None,
            "pdf_url": None,
            "message": "Certification échouée",
            "error": response.get('error')
        }
    
    # ==================== ÉTAPE 5 : CERTIFICATION RÉUSSIE ====================
    
    # Extraire les données de la réponse FNE
    fne_data = response.get('data', {})
    
    facture.status = "CERTIFIÉE"
    facture.fne_reference = fne_data.get('reference')
    facture.fne_token = fne_data.get('token')
    facture.fne_balance_sticker = fne_data.get('balance_sticker')
    facture.fne_warning = fne_data.get('warning', False)
    facture.certified_at = datetime.utcnow()
    facture.error_message = None
    facture.error_code = None
    
    # Sauvegarder les IDs FNE des items (pour les avoirs)
    if 'invoice' in fne_data and 'items' in fne_data['invoice']:
        fne_items = fne_data['invoice']['items']
        
        for idx, db_item in enumerate(facture.items):
            if idx < len(fne_items):
                db_item.fne_item_id = fne_items[idx].get('id')
    
    db.commit()
    
    logger.info(f"✅ Facture certifiée: {facture.fne_reference}")
    
    # ==================== ÉTAPE 6 : GÉNÉRER LE PDF ====================
    
    try:
        pdf_path = generate_pdf_for_facture(facture, client, current_user)
        
        facture.pdf_file_path = pdf_path
        db.commit()
        
        logger.info(f"✅ PDF généré: {pdf_path}")
    
    except Exception as e:
        logger.error(f"⚠️ Erreur génération PDF: {str(e)}")
        # On ne fait pas échouer la certification si le PDF échoue
    
    # ==================== ÉTAPE 7 : LOG DE SUCCÈS ====================
    
    log = Log(
        user_id=current_user.id,
        facture_id=facture.id,
        action="CERTIFICATION_SUCCESS",
        status="SUCCESS",
        message=f"Facture certifiée avec succès: {facture.fne_reference}",
        response_payload=response
    )
    db.add(log)
    db.commit()
    
    return {
        "success": True,
        "facture_id": facture_id,
        "fne_reference": facture.fne_reference,
        "fne_token": facture.fne_token,
        "qr_code_url": facture.fne_token,
        "pdf_url": f"/api/factures/{facture_id}/download-pdf",
        "message": "Facture certifiée avec succès",
        "error": None
    }


@router.post("/avoir/{facture_id}", response_model=CertificationResponse)
def create_avoir(
    facture_id: UUID,
    avoir_data: AvoirCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crée un avoir (refund) pour une facture certifiée
    """
    # Récupérer la facture d'origine
    original_facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not original_facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture d'origine non trouvée"
        )
    
    # Vérifier que la facture est certifiée
    if original_facture.status != "CERTIFIÉE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seules les factures certifiées peuvent avoir un avoir"
        )
    
    # Vérifier l'API KEY
    if not current_user.api_key_fne:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vous devez configurer votre API KEY FNE"
        )
    
    # Construire le payload pour l'avoir
    items_with_fne_ids = []
    
    for avoir_item in avoir_data.items:
        # Trouver l'item dans la facture d'origine
        db_item = db.query(Facture).join(Facture.items).filter(
            Facture.id == avoir_item.id
        ).first()
        
        if not db_item or not db_item.fne_item_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Item {avoir_item.id} non trouvé ou sans ID FNE"
            )
        
        items_with_fne_ids.append({
            "id": str(db_item.fne_item_id),
            "quantity": avoir_item.quantity
        })
    
    # Déchiffrer l'API KEY
    api_key = decrypt_api_key(current_user.api_key_fne)
    fne_client = FNEClient(api_key, current_user.fne_environment)
    
    # Envoyer à FNE
    try:
        # Construire le payload
        payload = PayloadBuilder.build_refund_payload(items_with_fne_ids)
        
        # Appeler l'API FNE
        response = fne_client.refund_invoice(
            str(original_facture.fne_reference),
            payload['items']
        )
        
        if not response.get('success'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=response.get('error', 'Erreur lors de la création de l\'avoir')
            )
        
        # Créer une nouvelle facture pour l'avoir
        avoir_facture = Facture(
            user_id=current_user.id,
            client_id=original_facture.client_id,
            invoice_type=original_facture.invoice_type,
            template=original_facture.template,
            payment_method=original_facture.payment_method,
            status="CERTIFIÉE",
            parent_facture_id=original_facture.id,
            is_avoir=True,
            fne_reference=response['data'].get('reference'),
            fne_token=response['data'].get('token'),
            certified_at=datetime.utcnow()
        )
        
        db.add(avoir_facture)
        db.commit()
        db.refresh(avoir_facture)
        
        logger.info(f"✅ Avoir créé: {avoir_facture.fne_reference}")
        
        return {
            "success": True,
            "facture_id": avoir_facture.id,
            "fne_reference": avoir_facture.fne_reference,
            "fne_token": avoir_facture.fne_token,
            "qr_code_url": avoir_facture.fne_token,
            "pdf_url": None,
            "message": "Avoir créé avec succès",
            "error": None
        }
    
    except Exception as e:
        logger.error(f"❌ Erreur création avoir: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    
    finally:
        fne_client.close()


@router.get("/verify/{fne_reference}")
def verify_facture(
    fne_reference: str,
    db: Session = Depends(get_db)
):
    """
    Vérifie une facture via sa référence FNE (public)
    """
    facture = db.query(Facture).filter(Facture.fne_reference == fne_reference).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    return {
        "fne_reference": facture.fne_reference,
        "status": facture.status,
        "total_ttc": float(facture.total_ttc),
        "certified_at": facture.certified_at.isoformat() if facture.certified_at else None,
        "qr_code_url": facture.fne_token
    }