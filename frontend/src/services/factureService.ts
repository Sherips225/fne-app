/**
 * Service de gestion des factures
 */
import api from './api';
import {
  Facture,
  FactureCreate,
  FactureListResponse,
  ExcelUploadResponse,
  CertificationResponse,
} from '@/types/facture';

class FactureService {
  /**
   * Crée une nouvelle facture
   */
  async create(data: FactureCreate): Promise<Facture> {
    const response = await api.post<Facture>('/factures', data);
    return response.data;
  }

  /**
   * Récupère la liste des factures
   */
  async list(params?: {
    page?: number;
    page_size?: number;
    status?: string;
    client_id?: string;
    invoice_type?: string;
  }): Promise<FactureListResponse> {
    const response = await api.get<FactureListResponse>('/factures', { params });
    return response.data;
  }

  /**
   * Récupère une facture par ID
   */
  async get(factureId: string): Promise<Facture> {
    const response = await api.get<Facture>(`/factures/${factureId}`);
    return response.data;
  }

  /**
   * Met à jour une facture (brouillon uniquement)
   */
  async update(factureId: string, data: Partial<FactureCreate>): Promise<Facture> {
    const response = await api.put<Facture>(`/factures/${factureId}`, data);
    return response.data;
  }

  /**
   * Supprime une facture (brouillon uniquement)
   */
  async delete(factureId: string): Promise<void> {
    await api.delete(`/factures/${factureId}`);
  }

  /**
   * Upload un fichier Excel pour créer une facture
   */
  async uploadExcel(
    file: File,
    clientId: string,
    invoiceType: string,
    template: string,
    paymentMethod: string
  ): Promise<ExcelUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const params = {
      client_id: clientId,
      invoice_type: invoiceType,
      template: template,
      payment_method: paymentMethod,
    };

    const response = await api.post<ExcelUploadResponse>(
      '/factures/upload-excel',
      formData,
      {
        params,
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );

    return response.data;
  }

  /**
   * Télécharge le PDF d'une facture certifiée
   */
  async downloadPDF(factureId: string): Promise<Blob> {
    const response = await api.get(`/factures/${factureId}/download-pdf`, {
      responseType: 'blob',
    });
    return response.data;
  }

  /**
   * Certifie une facture auprès de l'API FNE
   */
  async certify(factureId: string): Promise<CertificationResponse> {
    const response = await api.post<CertificationResponse>(`/fne/certify/${factureId}`);
    return response.data;
  }

  /**
   * Crée un avoir pour une facture
   */
  async createAvoir(
    factureId: string,
    items: Array<{ id: string; quantity: number }>
  ): Promise<CertificationResponse> {
    const response = await api.post<CertificationResponse>(
      `/fne/avoir/${factureId}`,
      { items }
    );
    return response.data;
  }
}

export default new FactureService();