"""
Builder de payloads JSON conformes à l'API FNE DGI
Construit les payloads pour les factures de vente et bordereaux d'achat
"""
from typing import Dict, Any, List, Optional
from app.models.facture import Facture, FactureItem
from app.models.client import Client
from loguru import logger


class PayloadBuilder:
    """
    Constructeur de payloads JSON pour l'API FNE
    Assure la conformité stricte avec la documentation DGI
    """
    
    @staticmethod
    def build_invoice_payload(facture: Facture, client: Client) -> Dict[str, Any]:
        """
        Construit le payload JSON pour une facture de vente ou bordereau d'achat
        
        Args:
            facture: Objet Facture SQLAlchemy
            client: Objet Client SQLAlchemy
        
        Returns:
            Payload JSON conforme à l'API FNE
        """
        # Déterminer le type de facture
        invoice_type = facture.invoice_type  # 'sale' ou 'purchase'
        
        # Payload de base
        payload = {
            "invoiceType": invoice_type,
            "paymentMethod": facture.payment_method,
            "template": facture.template,
            "isRne": facture.is_rne,
        }
        
        # RNE si applicable
        if facture.is_rne and facture.rne_number:
            payload["rne"] = facture.rne_number
        
        # Informations client
        if facture.template == "B2B":
            # Pour B2B, le NCC est obligatoire
            payload["clientNcc"] = client.ncc
        
        payload["clientCompanyName"] = client.company_name
        payload["clientPhone"] = client.phone
        payload["clientEmail"] = client.email or ""
        
        # Vendeur (optionnel)
        if facture.commercial_message:
            payload["clientSellerName"] = ""  # Peut être rempli si nécessaire
        
        # Point de vente
        if facture.point_of_sale:
            payload["pointOfSale"] = facture.point_of_sale
        else:
            payload["pointOfSale"] = "1"  # Valeur par défaut
        
        if facture.establishment:
            payload["establishment"] = facture.establishment
        else:
            payload["establishment"] = "Siège"  # Valeur par défaut
        
        # Messages
        if facture.commercial_message:
            payload["commercialMessage"] = facture.commercial_message
        
        if facture.footer:
            payload["footer"] = facture.footer
        
        # Devises étrangères (B2F)
        if facture.foreign_currency:
            payload["foreignCurrency"] = facture.foreign_currency
            payload["foreignCurrencyRate"] = float(facture.foreign_currency_rate)
        else:
            payload["foreignCurrency"] = ""
            payload["foreignCurrencyRate"] = 0
        
        # Items
        payload["items"] = PayloadBuilder._build_items(facture.items, invoice_type)
        
        # Taxes personnalisées globales (si présentes dans les items)
        # On ne les met pas au niveau global pour simplifier
        
        # Remise globale
        if facture.total_discount:
            payload["discount"] = float(facture.total_discount)
        
        logger.debug(f"Payload construit pour facture {facture.id}")
        
        return payload
    
    @staticmethod
    def _build_items(items: List[FactureItem], invoice_type: str) -> List[Dict[str, Any]]:
        """
        Construit la liste des items pour le payload
        
        Args:
            items: Liste des FactureItem
            invoice_type: Type de facture ('sale' ou 'purchase')
        
        Returns:
            Liste des items au format FNE
        """
        payload_items = []
        
        for item in items:
            item_data = {
                "reference": item.reference or "",
                "description": item.description,
                "quantity": float(item.quantity),
                "amount": float(item.amount),
                "discount": float(item.discount) if item.discount else 0,
                "measurementUnit": item.measurement_unit or "pcs"
            }
            
            # Pour les ventes, ajouter les taxes
            if invoice_type == "sale":
                item_data["taxes"] = item.taxes
                
                # Taxes personnalisées sur l'item
                if item.custom_taxes:
                    custom_taxes_list = []
                    for tax in item.custom_taxes:
                        custom_taxes_list.append({
                            "name": tax.get("name"),
                            "amount": tax.get("amount")
                        })
                    
                    if custom_taxes_list:
                        item_data["customTaxes"] = custom_taxes_list
            
            payload_items.append(item_data)
        
        return payload_items
    
    @staticmethod
    def build_refund_payload(original_items_with_qty: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Construit le payload pour un avoir (refund)
        
        Args:
            original_items_with_qty: Liste des items avec leurs IDs FNE et quantités à retourner
                Format: [{"id": "uuid", "quantity": 10}, ...]
        
        Returns:
            Payload JSON pour l'avoir
        """
        payload = {
            "items": []
        }
        
        for item in original_items_with_qty:
            payload["items"].append({
                "id": item["id"],
                "quantity": item["quantity"]
            })
        
        logger.debug(f"Payload avoir construit avec {len(payload['items'])} items")
        
        return payload
    
    @staticmethod
    def validate_payload(payload: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Valide un payload avant envoi à FNE
        
        Args:
            payload: Payload à valider
        
        Returns:
            Tuple (is_valid, error_message)
        """
        # Champs obligatoires
        required_fields = [
            "invoiceType",
            "paymentMethod",
            "template",
            "clientCompanyName",
            "clientPhone",
            "items"
        ]
        
        for field in required_fields:
            if field not in payload:
                return False, f"Champ obligatoire manquant: {field}"
        
        # Vérifier que items n'est pas vide
        if not payload["items"]:
            return False, "La facture doit contenir au moins un item"
        
        # Vérifier template
        if payload["template"] not in ["B2B", "B2C", "B2G", "B2F"]:
            return False, f"Template invalide: {payload['template']}"
        
        # Vérifier NCC pour B2B
        if payload["template"] == "B2B" and "clientNcc" not in payload:
            return False, "Le NCC est obligatoire pour les factures B2B"
        
        # Vérifier devises pour B2F
        if payload["template"] == "B2F":
            if payload.get("foreignCurrency") and not payload.get("foreignCurrencyRate"):
                return False, "Le taux de change est obligatoire pour les devises étrangères"
        
        return True, None