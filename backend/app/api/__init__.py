"""
Package API - Importe tous les routers
"""
from app.api import auth, users, clients, factures, fne

__all__ = [
    "auth",
    "users",
    "clients",
    "factures",
    "fne"
]