/**
 * Types TypeScript pour Client
 */

export type ClientType = 'B2B' | 'B2C' | 'B2G' | 'B2F';

export interface Client {
  id: string;
  user_id: string;
  ncc: string | null;
  company_name: string;
  phone: string;
  email: string | null;
  rccm: string | null;
  address: string | null;
  city: string | null;
  country: string;
  client_type: ClientType;
  created_at: string;
  updated_at: string;
}

export interface ClientCreate {
  ncc?: string | null;
  company_name: string;
  phone: string;
  email?: string | null;
  rccm?: string | null;
  address?: string | null;
  city?: string | null;
  country?: string;
  client_type: ClientType;
}

export interface ClientUpdate {
  ncc?: string | null;
  company_name?: string;
  phone?: string;
  email?: string | null;
  rccm?: string | null;
  address?: string | null;
  city?: string | null;
  country?: string;
  client_type?: ClientType;
}

export interface ClientListResponse {
  clients: Client[];
  total: number;
  page: number;
  page_size: number;
}