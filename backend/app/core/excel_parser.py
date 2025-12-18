"""
Parser Excel pour les factures FNE
Lit et valide les fichiers Excel uploadés par les utilisateurs
"""
import pandas as pd
from typing import Dict, List, Any, Optional
from pathlib import Path
from loguru import logger


class ExcelParser:
    """
    Parser pour les fichiers Excel contenant des factures
    """
    
    def __init__(self, file_path: str):
        """
        Initialise le parser
        
        Args:
            file_path: Chemin vers le fichier Excel
        """
        self.file_path = Path(file_path)
        self.df: Optional[pd.DataFrame] = None
        self.errors: List[str] = []
    
    def validate_file(self) -> bool:
        """
        Valide que le fichier existe et est au bon format
        
        Returns:
            True si le fichier est valide
        """
        if not self.file_path.exists():
            self.errors.append(f"Le fichier {self.file_path} n'existe pas")
            return False
        
        if self.file_path.suffix not in ['.xlsx', '.xls']:
            self.errors.append(f"Format de fichier invalide. Seuls .xlsx et .xls sont acceptés")
            return False
        
        return True
    
    def read_excel(self) -> bool:
        """
        Lit le fichier Excel dans un DataFrame pandas
        
        Returns:
            True si la lecture est réussie
        """
        try:
            # Lire le fichier Excel
            self.df = pd.read_excel(self.file_path, sheet_name=0)
            
            # Nettoyer les noms de colonnes (enlever espaces)
            self.df.columns = self.df.columns.str.strip()
            
            logger.info(f"Fichier Excel lu: {len(self.df)} lignes")
            return True
        
        except Exception as e:
            self.errors.append(f"Erreur lors de la lecture du fichier: {str(e)}")
            logger.error(f"Erreur lecture Excel: {str(e)}")
            return False
    
    def validate_columns(self, required_columns: List[str]) -> bool:
        """
        Valide que toutes les colonnes requises sont présentes
        
        Args:
            required_columns: Liste des colonnes obligatoires
        
        Returns:
            True si toutes les colonnes sont présentes
        """
        missing_columns = [col for col in required_columns if col not in self.df.columns]
        
        if missing_columns:
            self.errors.append(f"Colonnes manquantes: {', '.join(missing_columns)}")
            return False
        
        return True
    
    def parse_facture_data(self) -> Optional[Dict[str, Any]]:
        """
        Parse les données de facture depuis l'Excel
        
        Expected columns:
            - reference (optionnel)
            - description (obligatoire)
            - quantity (obligatoire)
            - measurement_unit (optionnel)
            - amount (obligatoire)
            - discount (optionnel, défaut 0)
            - taxes (obligatoire, ex: "TVA" ou "TVA,TVAB")
            - custom_tax_name (optionnel)
            - custom_tax_rate (optionnel)
        
        Returns:
            Dictionnaire avec les données de facture ou None en cas d'erreur
        """
        if not self.validate_file():
            return None
        
        if not self.read_excel():
            return None
        
        # Colonnes obligatoires pour les items
        required_columns = ['description', 'quantity', 'amount', 'taxes']
        
        if not self.validate_columns(required_columns):
            return None
        
        # Parser les items
        items = []
        
        for idx, row in self.df.iterrows():
            try:
                # Vérifier que la description n'est pas vide
                if pd.isna(row['description']) or str(row['description']).strip() == '':
                    self.errors.append(f"Ligne {idx + 2}: Description manquante")
                    continue
                
                # Parser les taxes (peut être "TVA" ou "TVA,TVAB")
                taxes_str = str(row['taxes']).strip().upper()
                taxes = [tax.strip() for tax in taxes_str.split(',')]
                
                # Construire l'item
                item = {
                    'reference': str(row.get('reference', '')).strip() if not pd.isna(row.get('reference')) else None,
                    'description': str(row['description']).strip(),
                    'quantity': float(row['quantity']),
                    'measurement_unit': str(row.get('measurement_unit', '')).strip() if not pd.isna(row.get('measurement_unit')) else None,
                    'amount': float(row['amount']),
                    'discount': float(row.get('discount', 0)) if not pd.isna(row.get('discount')) else 0,
                    'taxes': taxes
                }
                
                # Ajouter les taxes personnalisées si présentes
                custom_taxes = []
                if not pd.isna(row.get('custom_tax_name')) and not pd.isna(row.get('custom_tax_rate')):
                    # Peut contenir plusieurs taxes séparées par ","
                    tax_names = str(row['custom_tax_name']).split(',')
                    tax_rates = str(row['custom_tax_rate']).split(',')
                    
                    for name, rate in zip(tax_names, tax_rates):
                        custom_taxes.append({
                            'name': name.strip(),
                            'amount': float(rate.strip())
                        })
                
                if custom_taxes:
                    item['custom_taxes'] = custom_taxes
                
                items.append(item)
            
            except Exception as e:
                self.errors.append(f"Ligne {idx + 2}: {str(e)}")
                logger.error(f"Erreur parsing ligne {idx + 2}: {str(e)}")
        
        if not items:
            self.errors.append("Aucun item valide trouvé dans le fichier")
            return None
        
        logger.info(f"✅ {len(items)} items parsés depuis l'Excel")
        
        return {
            'items': items,
            'total_items': len(items)
        }
    
    def get_errors(self) -> List[str]:
        """
        Retourne la liste des erreurs rencontrées
        
        Returns:
            Liste des messages d'erreur
        """
        return self.errors


# ==================== FONCTIONS UTILITAIRES ====================

def validate_excel_structure(file_path: str) -> Dict[str, Any]:
    """
    Valide la structure d'un fichier Excel sans parser les données
    
    Args:
        file_path: Chemin vers le fichier Excel
    
    Returns:
        Dictionnaire avec le résultat de la validation
    """
    parser = ExcelParser(file_path)
    
    if not parser.validate_file():
        return {
            'valid': False,
            'errors': parser.get_errors()
        }
    
    if not parser.read_excel():
        return {
            'valid': False,
            'errors': parser.get_errors()
        }
    
    # Vérifier les colonnes
    required_columns = ['description', 'quantity', 'amount', 'taxes']
    
    if not parser.validate_columns(required_columns):
        return {
            'valid': False,
            'errors': parser.get_errors()
        }
    
    return {
        'valid': True,
        'columns': list(parser.df.columns),
        'row_count': len(parser.df),
        'message': f"Fichier valide avec {len(parser.df)} lignes"
    }