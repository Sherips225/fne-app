"""
Endpoints de gestion des clients
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.models.user import User
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse, ClientList
from app.api.dependencies import get_current_user
from loguru import logger

router = APIRouter()


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(
    client_data: ClientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crée un nouveau client pour l'utilisateur authentifié
    """
    # Vérifier si un client avec ce NCC existe déjà pour cet utilisateur
    if client_data.ncc:
        existing = db.query(Client).filter(
            Client.user_id == current_user.id,
            Client.ncc == client_data.ncc
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Un client avec le NCC {client_data.ncc} existe déjà"
            )
    
    # Créer le client
    new_client = Client(
        user_id=current_user.id,
        **client_data.model_dump()
    )
    
    db.add(new_client)
    db.commit()
    db.refresh(new_client)
    
    logger.info(f"✅ Nouveau client créé: {new_client.company_name}")
    
    return new_client


@router.get("/", response_model=ClientList)
def list_clients(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    client_type: Optional[str] = None
):
    """
    Liste les clients de l'utilisateur authentifié
    """
    query = db.query(Client).filter(Client.user_id == current_user.id)
    
    # Filtres
    if search:
        query = query.filter(
            Client.company_name.ilike(f"%{search}%") |
            Client.ncc.ilike(f"%{search}%")
        )
    
    if client_type:
        query = query.filter(Client.client_type == client_type)
    
    # Total
    total = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    clients = query.order_by(Client.created_at.desc()).offset(offset).limit(page_size).all()
    
    return {
        "clients": clients,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Récupère un client spécifique
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client non trouvé"
        )
    
    return client


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: UUID,
    client_data: ClientUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Met à jour un client
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client non trouvé"
        )
    
    # Mise à jour des champs
    for key, value in client_data.model_dump(exclude_unset=True).items():
        setattr(client, key, value)
    
    db.commit()
    db.refresh(client)
    
    logger.info(f"✅ Client mis à jour: {client.company_name}")
    
    return client


@router.delete("/{client_id}")
def delete_client(
    client_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Supprime un client
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client non trouvé"
        )
    
    db.delete(client)
    db.commit()
    
    logger.info(f"✅ Client supprimé: {client.company_name}")
    
    return {
        "success": True,
        "message": "Client supprimé avec succès"
    }