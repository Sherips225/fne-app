/**
 * Store Zustand pour les clients
 */
import { create } from 'zustand';
import { Client, ClientCreate, ClientUpdate } from '@/types/client';
import clientService from '@/services/clientService';
import { toast } from 'react-toastify';

interface ClientState {
  clients: Client[];
  currentClient: Client | null;
  total: number;
  page: number;
  pageSize: number;
  isLoading: boolean;
  error: string | null;

  // Actions
  fetchClients: (params?: { page?: number; page_size?: number; search?: string }) => Promise<void>;
  fetchClient: (clientId: string) => Promise<void>;
  createClient: (data: ClientCreate) => Promise<void>;
  updateClient: (clientId: string, data: ClientUpdate) => Promise<void>;
  deleteClient: (clientId: string) => Promise<void>;
  setCurrentClient: (client: Client | null) => void;
}

export const useClientStore = create<ClientState>((set, get) => ({
  clients: [],
  currentClient: null,
  total: 0,
  page: 1,
  pageSize: 20,
  isLoading: false,
  error: null,

  /**
   * Récupérer la liste des clients
   */
  fetchClients: async (params) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await clientService.list(params);
      set({
        clients: response.clients,
        total: response.total,
        page: response.page,
        pageSize: response.page_size,
        isLoading: false,
      });
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors du chargement des clients';
      set({ error: errorMsg, isLoading: false });
    }
  },

  /**
   * Récupérer un client par ID
   */
  fetchClient: async (clientId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      const client = await clientService.get(clientId);
      set({ currentClient: client, isLoading: false });
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Client non trouvé';
      set({ error: errorMsg, isLoading: false });
    }
  },

  /**
   * Créer un nouveau client
   */
  createClient: async (data: ClientCreate) => {
    set({ isLoading: true, error: null });
    
    try {
      const newClient = await clientService.create(data);
      set((state) => ({
        clients: [newClient, ...state.clients],
        total: state.total + 1,
        isLoading: false,
      }));
      toast.success('Client créé avec succès');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la création';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Mettre à jour un client
   */
  updateClient: async (clientId: string, data: ClientUpdate) => {
    set({ isLoading: true, error: null });
    
    try {
      const updatedClient = await clientService.update(clientId, data);
      set((state) => ({
        clients: state.clients.map((c) => (c.id === clientId ? updatedClient : c)),
        currentClient: state.currentClient?.id === clientId ? updatedClient : state.currentClient,
        isLoading: false,
      }));
      toast.success('Client mis à jour');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la mise à jour';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Supprimer un client
   */
  deleteClient: async (clientId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      await clientService.delete(clientId);
      set((state) => ({
        clients: state.clients.filter((c) => c.id !== clientId),
        total: state.total - 1,
        isLoading: false,
      }));
      toast.success('Client supprimé');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de la suppression';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Définir le client actuel
   */
  setCurrentClient: (client: Client | null) => {
    set({ currentClient: client });
  },
}));