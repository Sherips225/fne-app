"""
Générateur de PDF pour les factures FNE certifiées
Génère des PDF conformes aux exigences DGI avec QR Code
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
import qrcode
from io import BytesIO
from typing import Dict, Any
from pathlib import Path
from datetime import datetime
from app.models.facture import Facture
from app.models.client import Client
from app.models.user import User
from loguru import logger


class PDFGenerator:
    """
    Générateur de PDF pour les factures FNE certifiées
    """
    
    def __init__(self, output_dir: str = "./pdfs"):
        """
        Initialise le générateur PDF
        
        Args:
            output_dir: Répertoire de sortie pour les PDF
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_qr_code(self, url: str) -> BytesIO:
        """
        Génère un QR code pour l'URL de vérification FNE
        
        Args:
            url: URL de vérification FNE
        
        Returns:
            BytesIO contenant l'image du QR code
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Sauvegarder dans un BytesIO
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        return buffer
    
    def generate_invoice_pdf(
        self,
        facture: Facture,
        client: Client,
        user: User,
        qr_code_url: str
    ) -> str:
        """
        Génère un PDF pour une facture certifiée FNE
        
        Args:
            facture: Objet Facture
            client: Objet Client
            user: Objet User (entreprise émettrice)
            qr_code_url: URL de vérification FNE
        
        Returns:
            Chemin vers le fichier PDF généré
        """
        # Nom du fichier
        filename = f"facture_{facture.fne_reference}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = self.output_dir / filename
        
        # Créer le document PDF
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm
        )
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=12,
            alignment=1  # Center
        )
        
        # Éléments du PDF
        elements = []
        
        # ==================== EN-TÊTE ====================
        
        # Logo FNE (texte)
        fne_logo = Paragraph("<b>FACTURE NORMALISÉE ÉLECTRONIQUE</b>", title_style)
        elements.append(fne_logo)
        elements.append(Spacer(1, 10*mm))
        
        # Informations émetteur et client côte à côte
        info_data = [
            [
                Paragraph(f"<b>Émetteur</b><br/>{user.company_name}<br/>NCC: {user.company_ncc}<br/>", styles['Normal']),
                Paragraph(f"<b>Client</b><br/>{client.company_name}<br/>NCC: {client.ncc or 'N/A'}<br/>Tél: {client.phone}", styles['Normal'])
            ]
        ]
        
        info_table = Table(info_data, colWidths=[90*mm, 90*mm])
        info_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOX', (0, 0), (-1, -1), 1, colors.grey),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f5f5'))
        ]))
        
        elements.append(info_table)
        elements.append(Spacer(1, 10*mm))
        
        # Informations facture
        facture_info = [
            ['Numéro FNE:', facture.fne_reference or 'N/A'],
            ['Date:', facture.created_at.strftime('%d/%m/%Y %H:%M') if facture.created_at else 'N/A'],
            ['Type:', 'Vente' if facture.invoice_type == 'sale' else 'Bordereau d\'achat'],
            ['Paiement:', facture.payment_method],
        ]
        
        facture_table = Table(facture_info, colWidths=[50*mm, 130*mm])
        facture_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e0e0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        elements.append(facture_table)
        elements.append(Spacer(1, 10*mm))
        
        # ==================== TABLEAU DES ITEMS ====================
        
        # En-tête du tableau
        items_data = [
            ['Réf', 'Description', 'Qté', 'P.U. HT', 'Remise', 'Total HT', 'TVA', 'Total TTC']
        ]
        
        # Lignes d'items
        for item in facture.items:
            tva_str = ', '.join(item.taxes)
            
            items_data.append([
                item.reference or '-',
                item.description[:40],  # Limiter la longueur
                f"{item.quantity}",
                f"{item.amount:,.0f}",
                f"{item.discount}%",
                f"{item.total_ht:,.0f}",
                tva_str,
                f"{item.total_ttc:,.0f}"
            ])
        
        items_table = Table(items_data, colWidths=[20*mm, 50*mm, 15*mm, 25*mm, 20*mm, 25*mm, 15*mm, 25*mm])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4CAF50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        
        elements.append(items_table)
        elements.append(Spacer(1, 10*mm))
        
        # ==================== TOTAUX ====================
        
        totaux_data = [
            ['Total HT:', f"{facture.total_ht:,.0f} FCFA"],
            ['Remise:', f"{facture.total_discount:,.0f} FCFA"],
            ['TVA:', f"{facture.total_tva:,.0f} FCFA"],
            ['Total TTC:', f"{facture.total_ttc:,.0f} FCFA"],
        ]
        
        totaux_table = Table(totaux_data, colWidths=[120*mm, 60*mm])
        totaux_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#4CAF50')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        elements.append(totaux_table)
        elements.append(Spacer(1, 15*mm))
        
        # ==================== QR CODE ====================
        
        # Générer le QR code
        qr_buffer = self.generate_qr_code(qr_code_url)
        qr_image = Image(qr_buffer, width=40*mm, height=40*mm)
        
        qr_data = [
            [qr_image, Paragraph(f"<b>Vérification DGI</b><br/>Scannez ce QR Code<br/><font size=8>{facture.fne_reference}</font>", styles['Normal'])]
        ]
        
        qr_table = Table(qr_data, colWidths=[50*mm, 130*mm])
        qr_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOX', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        elements.append(qr_table)
        elements.append(Spacer(1, 10*mm))
        
        # Footer
        footer = Paragraph(
            f"<i>Facture générée le {datetime.now().strftime('%d/%m/%Y à %H:%M')}<br/>"
            f"Certifiée par la Direction Générale des Impôts de Côte d'Ivoire</i>",
            styles['Normal']
        )
        elements.append(footer)
        
        # Construire le PDF
        doc.build(elements)
        
        logger.info(f"✅ PDF généré: {filepath}")
        
        return str(filepath)


# ==================== FONCTION UTILITAIRE ====================

def generate_pdf_for_facture(facture: Facture, client: Client, user: User) -> str:
    """
    Fonction utilitaire pour générer un PDF de facture
    
    Args:
        facture: Facture certifiée
        client: Client de la facture
        user: Utilisateur émetteur
    
    Returns:
        Chemin vers le PDF généré
    """
    if not facture.fne_token:
        raise ValueError("La facture doit être certifiée avant de générer le PDF")
    
    generator = PDFGenerator()
    pdf_path = generator.generate_invoice_pdf(
        facture=facture,
        client=client,
        user=user,
        qr_code_url=facture.fne_token
    )
    
    return pdf_path