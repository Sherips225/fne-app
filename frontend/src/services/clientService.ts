/**
 * Service de gestion des clients
 */
import api from './api';
import { Client, ClientCreate, ClientUpdate, ClientListResponse } from '@/types/client';

class ClientService {
  /**
   * Crée un nouveau client
   */
  async create(data: ClientCreate): Promise<Client> {
    const response = await api.post<Client>('/clients', data);
    return response.data;
  }

  /**
   * Récupère la liste des clients
   */
  async list(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    client_type?: string;
  }): Promise<ClientListResponse> {
    const response = await api.get<ClientListResponse>('/clients', { params });
    return response.data;
  }

  /**
   * Récupère un client par ID
   */
  async get(clientId: string): Promise<Client> {
    const response = await api.get<Client>(`/clients/${clientId}`);
    return response.data;
  }

  /**
   * Met à jour un client
   */
  async update(clientId: string, data: ClientUpdate): Promise<Client> {
    const response = await api.put<Client>(`/clients/${clientId}`, data);
    return response.data;
  }

  /**
   * Supprime un client
   */
  async delete(clientId: string): Promise<void> {
    await api.delete(`/clients/${clientId}`);
  }
}

export default new ClientService();