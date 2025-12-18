"""
Client pour l'API FNE de la DGI
Gère toutes les communications avec la plateforme FNE officielle
"""
import httpx
from typing import Dict, Any, Optional
from app.config import settings
from loguru import logger


class FNEClient:
    """
    Client HTTP pour l'API FNE de la DGI
    Gère l'authentification Bearer Token et les appels aux endpoints
    """
    
    def __init__(self, api_key: str, environment: str = "test"):
        """
        Initialise le client FNE
        
        Args:
            api_key: API KEY fournie par la DGI
            environment: 'test' ou 'production'
        """
        self.api_key = api_key
        self.environment = environment
        
        # Sélectionner l'URL selon l'environnement
        if environment == "production":
            self.base_url = settings.FNE_PROD_URL
            self.verification_url = settings.FNE_PROD_VERIFICATION_URL
        else:
            self.base_url = settings.FNE_TEST_URL
            self.verification_url = settings.FNE_TEST_VERIFICATION_URL
        
        # Configuration du client HTTP
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=30.0,  # Timeout de 30 secondes
            headers=self._get_headers()
        )
        
        logger.info(f"Client FNE initialisé (environnement: {environment})")
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Construit les headers HTTP pour les requêtes FNE
        
        Returns:
            Headers HTTP avec Authorization Bearer
        """
        return {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def sign_invoice(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Certifie une facture de vente ou un bordereau d'achat
        Endpoint: POST /external/invoices/sign
        
        Args:
            payload: Données de la facture au format FNE
        
        Returns:
            Réponse de l'API FNE
        
        Raises:
            HTTPError: En cas d'erreur HTTP
            ValueError: En cas d'erreur de validation
        """
        try:
            logger.info(f"Envoi facture à FNE: {payload.get('invoiceType')}")
            
            response = self.client.post(
                "/external/invoices/sign",
                json=payload
            )
            
            # Log de la requête et réponse pour audit
            logger.debug(f"FNE Request: {payload}")
            logger.debug(f"FNE Response Status: {response.status_code}")
            logger.debug(f"FNE Response Body: {response.text}")
            
            # Vérifier le code de statut
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ Facture certifiée: {result.get('reference')}")
                return {
                    "success": True,
                    "data": result,
                    "status_code": 200
                }
            
            elif response.status_code == 400:
                error_data = response.json()
                logger.error(f"❌ Erreur 400: {error_data.get('message')}")
                return {
                    "success": False,
                    "error": error_data.get('message', 'Erreur dans la requête'),
                    "error_code": "bad_request",
                    "status_code": 400,
                    "details": error_data
                }
            
            elif response.status_code == 401:
                logger.error("❌ Erreur 401: API Key invalide")
                return {
                    "success": False,
                    "error": "API Key invalide ou expirée",
                    "error_code": "unauthorized",
                    "status_code": 401
                }
            
            elif response.status_code == 500:
                logger.error("❌ Erreur 500: Serveur FNE indisponible")
                return {
                    "success": False,
                    "error": "Serveur FNE temporairement indisponible",
                    "error_code": "server_error",
                    "status_code": 500
                }
            
            else:
                logger.error(f"❌ Erreur inattendue: {response.status_code}")
                return {
                    "success": False,
                    "error": f"Erreur inattendue (code {response.status_code})",
                    "status_code": response.status_code
                }
        
        except httpx.RequestError as e:
            logger.error(f"❌ Erreur de connexion FNE: {str(e)}")
            return {
                "success": False,
                "error": f"Erreur de connexion à l'API FNE: {str(e)}",
                "error_code": "connection_error"
            }
        
        except Exception as e:
            logger.error(f"❌ Erreur inattendue: {str(e)}")
            return {
                "success": False,
                "error": f"Erreur inattendue: {str(e)}",
                "error_code": "unknown_error"
            }
    
    def refund_invoice(self, invoice_id: str, items: list) -> Dict[str, Any]:
        """
        Crée un avoir (refund) pour une facture existante
        Endpoint: POST /external/invoices/{id}/refund
        
        Args:
            invoice_id: ID FNE de la facture d'origine
            items: Liste des items à retourner avec quantités
        
        Returns:
            Réponse de l'API FNE
        
        Raises:
            HTTPError: En cas d'erreur HTTP
        """
        try:
            logger.info(f"Création avoir pour facture: {invoice_id}")
            
            payload = {"items": items}
            
            response = self.client.post(
                f"/external/invoices/{invoice_id}/refund",
                json=payload
            )
            
            logger.debug(f"FNE Refund Request: {payload}")
            logger.debug(f"FNE Refund Response Status: {response.status_code}")
            
            if response.status_code == 201:
                result = response.json()
                logger.info(f"✅ Avoir créé: {result.get('reference')}")
                return {
                    "success": True,
                    "data": result,
                    "status_code": 201
                }
            
            elif response.status_code == 401:
                return {
                    "success": False,
                    "error": "API Key invalide",
                    "error_code": "unauthorized",
                    "status_code": 401
                }
            
            elif response.status_code == 500:
                return {
                    "success": False,
                    "error": "Serveur FNE indisponible",
                    "error_code": "server_error",
                    "status_code": 500
                }
            
            else:
                error_data = response.json() if response.text else {}
                return {
                    "success": False,
                    "error": error_data.get('message', 'Erreur lors de la création de l\'avoir'),
                    "status_code": response.status_code
                }
        
        except Exception as e:
            logger.error(f"❌ Erreur refund: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "error_code": "refund_error"
            }
    
    def get_verification_url(self, token: str) -> str:
        """
        Construit l'URL de vérification du QR code
        
        Args:
            token: Token UUID fourni par FNE
        
        Returns:
            URL complète de vérification
        """
        return f"{self.verification_url}/{token}"
    
    def close(self):
        """Ferme la connexion HTTP"""
        self.client.close()
        logger.info("Client FNE fermé")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()