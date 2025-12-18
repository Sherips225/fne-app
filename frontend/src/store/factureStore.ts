/**
 * Store Zustand pour les factures
 */
import { create } from 'zustand';
import { Facture, FactureCreate } from '@/types/facture';
import factureService from '@/services/factureService';
import { toast } from 'react-toastify';

interface FactureState {
  factures: Facture[];
  currentFacture: Facture | null;
  total: number;
  page: number;
  pageSize: number;
  isLoading: boolean;
  isCertifying: boolean;
  error: string | null;

  // Actions
  fetchFactures: (params?: {
    page?: number;
    page_size?: number;
    status?: string;
    client_id?: string;
  }) => Promise<void>;
  fetchFacture: (factureId: string) => Promise<void>;
  createFacture: (data: FactureCreate) => Promise<Facture>;
  deleteFacture: (factureId: string) => Promise<void>;
  uploadExcel: (file: File, clientId: string, invoiceType: string, template: string, paymentMethod: string) => Promise<string>;
  certifyFacture: (factureId: string) => Promise<void>;
  downloadPDF: (factureId: string) => Promise<void>;
  setCurrentFacture: (facture: Facture | null) => void;
}

export const useFactureStore = create<FactureState>((set, get) => ({
  factures: [],
  currentFacture: null,
  total: 0,
  page: 1,
  pageSize: 20,
  isLoading: false,
  isCertifying: false,
  error: null,

  /**
   * Récupérer la liste des factures
   */
  fetchFactures: async (params) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await factureService.list(params);
      set({
        factures: response.factures,
        total: response.total,
        page: response.page,
        pageSize: response.page_size,
        isLoading: false,
      });
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors du chargement des factures';
      set({ error: errorMsg, isLoading: false });
    }
  },

  /**
   * Récupérer une facture par ID
   */
  fetchFacture: async (factureId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      const facture = await factureService.get(factureId);
      set({ currentFacture: facture, isLoading: false });
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Facture non trouvée';
      set({ error: errorMsg, isLoading: false });
    }
  },

  /**
   * Créer une nouvelle facture
   */
  createFacture: async (data: FactureCreate) => {
    set({ isLoading: true, error: null });
    
    try {
      const newFacture = await factureService.create(data);
      set((state) => ({
        factures: [newFacture, ...state.factures],
        total: state.total + 1,
        isLoading: false,
      }));
      toast.success('Facture créée avec succès');
      return newFacture;
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la création';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Supprimer une facture
   */
  deleteFacture: async (factureId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      await factureService.delete(factureId);
      set((state) => ({
        factures: state.factures.filter((f) => f.id !== factureId),
        total: state.total - 1,
        isLoading: false,
      }));
      toast.success('Facture supprimée');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la suppression';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Upload un fichier Excel
   */
  uploadExcel: async (file, clientId, invoiceType, template, paymentMethod) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await factureService.uploadExcel(
        file,
        clientId,
        invoiceType,
        template,
        paymentMethod
      );
      
      // Recharger les factures
      await get().fetchFactures();
      
      toast.success(`Facture créée depuis Excel : ${response.total_items} articles`);
      return response.facture_id;
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de l\'upload Excel';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Certifier une facture auprès de l'API FNE
   */
  certifyFacture: async (factureId: string) => {
    set({ isCertifying: true, error: null });
    
    try {
      const response = await factureService.certify(factureId);
      
      if (response.success) {
        // Recharger la facture
        await get().fetchFacture(factureId);
        
        // Recharger la liste
        await get().fetchFactures({ page: get().page });
        
        toast.success(`Facture certifiée : ${response.fne_reference}`);
      } else {
        toast.error(response.error || 'Certification échouée');
      }
      
      set({ isCertifying: false });
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la certification';
      set({ error: errorMsg, isCertifying: false });
      throw error;
    }
  },

  /**
   * Télécharger le PDF d'une facture
   */
  downloadPDF: async (factureId: string) => {
    try {
      const blob = await factureService.downloadPDF(factureId);
      
      // Créer un lien de téléchargement
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `facture_${factureId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('PDF téléchargé');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors du téléchargement';
      toast.error(errorMsg);
      throw error;
    }
  },

  /**
   * Définir la facture actuelle
   */
  setCurrentFacture: (facture: Facture | null) => {
    set({ currentFacture: facture });
  },
}));