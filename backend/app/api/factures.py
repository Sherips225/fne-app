"""
Endpoints de gestion des factures
CRUD, upload Excel, génération
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pathlib import Path
from datetime import datetime
import shutil

from app.database import get_db
from app.models.user import User
from app.models.client import Client
from app.models.facture import Facture, FactureItem
from app.models.log import Log
from app.schemas.facture import (
    FactureCreate, FactureUpdate, FactureResponse,
    FactureList, FactureListFilters, ExcelUploadResponse
)
from app.api.dependencies import get_current_user
from app.config import settings, TAX_RATES
from app.core.excel_parser import ExcelParser
from loguru import logger

router = APIRouter()


# ==================== CALCULS DE MONTANTS ====================

def calculate_item_totals(item_data: dict, taxes: List[str]) -> dict:
    """
    Calcule les montants TTC d'un item
    
    Args:
        item_data: Données de l'item
        taxes: Liste des taxes (TVA, TVAB, etc.)
    
    Returns:
        Dict avec total_ht, tva_amount, total_ttc
    """
    quantity = float(item_data['quantity'])
    amount = float(item_data['amount'])
    discount_percent = float(item_data.get('discount', 0))
    
    # Montant HT avant remise
    total_ht_before_discount = quantity * amount
    
    # Remise
    discount_amount = total_ht_before_discount * (discount_percent / 100)
    
    # Total HT après remise
    total_ht = total_ht_before_discount - discount_amount
    
    # Calculer la TVA
    tva_amount = 0
    for tax in taxes:
        if tax in TAX_RATES:
            tva_amount += total_ht * (TAX_RATES[tax] / 100)
    
    # Taxes personnalisées
    custom_taxes_amount = 0
    if 'custom_taxes' in item_data and item_data['custom_taxes']:
        for custom_tax in item_data['custom_taxes']:
            custom_taxes_amount += total_ht * (float(custom_tax['amount']) / 100)
    
    # Total TTC
    total_ttc = total_ht + tva_amount + custom_taxes_amount
    
    return {
        'total_ht': round(total_ht, 2),
        'tva_amount': round(tva_amount, 2),
        'custom_taxes_amount': round(custom_taxes_amount, 2),
        'total_ttc': round(total_ttc, 2)
    }


# ==================== ENDPOINTS ====================

@router.post("/", response_model=FactureResponse, status_code=status.HTTP_201_CREATED)
def create_facture(
    facture_data: FactureCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crée une nouvelle facture (BROUILLON)
    """
    # Vérifier que le client appartient à l'utilisateur
    client = db.query(Client).filter(
        Client.id == facture_data.client_id,
        Client.user_id == current_user.id
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client non trouvé"
        )
    
    # Vérifier template B2B => client doit avoir NCC
    if facture_data.template == "B2B" and not client.ncc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le client doit avoir un NCC pour les factures B2B"
        )
    
    # Créer la facture
    new_facture = Facture(
        user_id=current_user.id,
        client_id=facture_data.client_id,
        invoice_type=facture_data.invoice_type,
        template=facture_data.template,
        payment_method=facture_data.payment_method,
        point_of_sale=facture_data.point_of_sale,
        establishment=facture_data.establishment,
        commercial_message=facture_data.commercial_message,
        footer=facture_data.footer,
        foreign_currency=facture_data.foreign_currency,
        foreign_currency_rate=facture_data.foreign_currency_rate,
        is_rne=facture_data.is_rne,
        rne_number=facture_data.rne_number,
        status="BROUILLON"
    )
    
    db.add(new_facture)
    db.flush()  # Pour obtenir l'ID
    
    # Calculer les totaux
    total_ht = 0
    total_tva = 0
    total_ttc = 0
    
    # Créer les items
    for idx, item_data in enumerate(facture_data.items):
        # Calculer les montants
        totals = calculate_item_totals(
            item_data.model_dump(),
            item_data.taxes
        )
        
        # Créer l'item
        new_item = FactureItem(
            facture_id=new_facture.id,
            line_number=idx + 1,
            reference=item_data.reference,
            description=item_data.description,
            quantity=item_data.quantity,
            measurement_unit=item_data.measurement_unit,
            amount=item_data.amount,
            discount=item_data.discount,
            taxes=item_data.taxes,
            tva_amount=totals['tva_amount'],
            custom_taxes=[tax.model_dump() for tax in item_data.custom_taxes] if item_data.custom_taxes else None,
            custom_taxes_amount=totals['custom_taxes_amount'],
            total_ht=totals['total_ht'],
            total_ttc=totals['total_ttc']
        )
        
        db.add(new_item)
        
        # Cumuler les totaux
        total_ht += totals['total_ht']
        total_tva += totals['tva_amount']
        total_ttc += totals['total_ttc']
    
    # Appliquer la remise globale si présente
    if facture_data.discount > 0:
        discount_amount = total_ht * (facture_data.discount / 100)
        new_facture.total_discount = discount_amount
        total_ht -= discount_amount
        # Recalculer TVA après remise
        total_tva = total_ht * 0.18  # Simplification (à adapter selon taxes)
        total_ttc = total_ht + total_tva
    
    # Mettre à jour les totaux de la facture
    new_facture.total_ht = total_ht
    new_facture.total_tva = total_tva
    new_facture.total_ttc = total_ttc
    
    db.commit()
    db.refresh(new_facture)
    
    # Log
    log = Log(
        user_id=current_user.id,
        facture_id=new_facture.id,
        action="FACTURE_CREATED",
        status="SUCCESS",
        message=f"Facture créée: {new_facture.id}"
    )
    db.add(log)
    db.commit()
    
    logger.info(f"✅ Facture créée: {new_facture.id}")
    
    return new_facture


@router.get("/", response_model=FactureList)
def list_factures(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    status_filter: Optional[str] = Query(None, alias="status"),
    client_id: Optional[UUID] = None,
    invoice_type: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    """
    Liste les factures de l'utilisateur avec filtres
    """
    query = db.query(Facture).filter(Facture.user_id == current_user.id)
    
    # Filtres
    if status_filter:
        query = query.filter(Facture.status == status_filter)
    
    if client_id:
        query = query.filter(Facture.client_id == client_id)
    
    if invoice_type:
        query = query.filter(Facture.invoice_type == invoice_type)
    
    # Total
    total = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    factures = query.order_by(Facture.created_at.desc()).offset(offset).limit(page_size).all()
    
    # Calculer total_pages
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "factures": factures,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


@router.get("/{facture_id}", response_model=FactureResponse)
def get_facture(
    facture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Récupère une facture spécifique
    """
    facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    return facture


@router.put("/{facture_id}", response_model=FactureResponse)
def update_facture(
    facture_id: UUID,
    facture_data: FactureUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Met à jour une facture (uniquement si BROUILLON)
    """
    facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    # Ne peut modifier que les brouillons
    if facture.status != "BROUILLON":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seules les factures en brouillon peuvent être modifiées"
        )
    
    # Mise à jour
    for key, value in facture_data.model_dump(exclude_unset=True).items():
        setattr(facture, key, value)
    
    db.commit()
    db.refresh(facture)
    
    logger.info(f"✅ Facture mise à jour: {facture.id}")
    
    return facture


@router.delete("/{facture_id}")
def delete_facture(
    facture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Supprime une facture (uniquement si BROUILLON)
    """
    facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    # Ne peut supprimer que les brouillons
    if facture.status != "BROUILLON":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seules les factures en brouillon peuvent être supprimées"
        )
    
    db.delete(facture)
    db.commit()
    
    logger.info(f"✅ Facture supprimée: {facture.id}")
    
    return {
        "success": True,
        "message": "Facture supprimée avec succès"
    }


# ==================== UPLOAD EXCEL ====================

@router.post("/upload-excel", response_model=ExcelUploadResponse)
async def upload_excel(
    file: UploadFile = File(...),
    client_id: UUID = Query(...),
    invoice_type: str = Query("sale"),
    template: str = Query("B2B"),
    payment_method: str = Query("cash"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload un fichier Excel et crée une facture
    """
    # Vérifier le client
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client non trouvé"
        )
    
    # Vérifier l'extension du fichier
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format de fichier invalide. Seuls .xlsx et .xls sont acceptés"
        )
    
    # Sauvegarder le fichier
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(exist_ok=True)
    
    file_path = upload_dir / f"{current_user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Parser le fichier Excel
    parser = ExcelParser(str(file_path))
    parsed_data = parser.parse_facture_data()
    
    if not parsed_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erreur lors du parsing: {', '.join(parser.get_errors())}"
        )
    
    # Créer la facture
    new_facture = Facture(
        user_id=current_user.id,
        client_id=client_id,
        invoice_type=invoice_type,
        template=template,
        payment_method=payment_method,
        status="BROUILLON",
        excel_file_path=str(file_path)
    )
    
    db.add(new_facture)
    db.flush()
    
    # Créer les items depuis l'Excel
    total_ht = 0
    total_tva = 0
    total_ttc = 0
    
    for idx, item_data in enumerate(parsed_data['items']):
        # Calculer les montants
        totals = calculate_item_totals(item_data, item_data['taxes'])
        
        new_item = FactureItem(
            facture_id=new_facture.id,
            line_number=idx + 1,
            reference=item_data.get('reference'),
            description=item_data['description'],
            quantity=item_data['quantity'],
            measurement_unit=item_data.get('measurement_unit'),
            amount=item_data['amount'],
            discount=item_data.get('discount', 0),
            taxes=item_data['taxes'],
            tva_amount=totals['tva_amount'],
            custom_taxes=item_data.get('custom_taxes'),
            custom_taxes_amount=totals['custom_taxes_amount'],
            total_ht=totals['total_ht'],
            total_ttc=totals['total_ttc']
        )
        
        db.add(new_item)
        
        total_ht += totals['total_ht']
        total_tva += totals['tva_amount']
        total_ttc += totals['total_ttc']
    
    # Mettre à jour les totaux
    new_facture.total_ht = total_ht
    new_facture.total_tva = total_tva
    new_facture.total_ttc = total_ttc
    
    db.commit()
    db.refresh(new_facture)
    
    logger.info(f"✅ Facture créée depuis Excel: {new_facture.id}")
    
    return {
        "facture_id": new_facture.id,
        "status": "BROUILLON",
        "message": "Facture créée avec succès depuis Excel",
        "total_items": len(parsed_data['items']),
        "total_ht": float(total_ht),
        "total_ttc": float(total_ttc)
    }


# ==================== TÉLÉCHARGEMENT PDF ====================

@router.get("/{facture_id}/download-pdf")
def download_pdf(
    facture_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Télécharge le PDF d'une facture certifiée
    """
    facture = db.query(Facture).filter(
        Facture.id == facture_id,
        Facture.user_id == current_user.id
    ).first()
    
    if not facture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    
    # Vérifier que la facture est certifiée et a un PDF
    if not facture.pdf_file_path or not Path(facture.pdf_file_path).exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF non disponible. La facture doit être certifiée."
        )
    
    return FileResponse(
        facture.pdf_file_path,
        media_type='application/pdf',
        filename=f"facture_{facture.fne_reference}.pdf"
    )