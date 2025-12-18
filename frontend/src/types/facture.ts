/**
 * Types TypeScript pour Facture
 */

export type FactureStatus = 'BROUILLON' | 'ENVOYÉE' | 'CERTIFIÉE' | 'REJETÉE';
export type InvoiceType = 'sale' | 'purchase';
export type Template = 'B2B' | 'B2C' | 'B2G' | 'B2F';
export type PaymentMethod = 'cash' | 'card' | 'check' | 'mobile-money' | 'transfer' | 'deferred';
export type TaxType = 'TVA' | 'TVAB' | 'TVAC' | 'TVAD';

export interface CustomTax {
  name: string;
  amount: number;
}

export interface FactureItem {
  id: string;
  facture_id: string;
  line_number: number;
  reference: string | null;
  description: string;
  quantity: number;
  measurement_unit: string | null;
  amount: number;
  discount: number;
  taxes: TaxType[];
  tva_amount: number;
  custom_taxes: CustomTax[] | null;
  total_ht: number;
  total_ttc: number;
  fne_item_id: string | null;
}

export interface Facture {
  id: string;
  user_id: string;
  client_id: string;
  invoice_type: InvoiceType;
  template: Template;
  status: FactureStatus;
  is_avoir: boolean;
  payment_method: PaymentMethod;
  total_ht: number;
  total_discount: number;
  total_tva: number;
  total_ttc: number;
  foreign_currency: string | null;
  foreign_currency_rate: number | null;
  point_of_sale: string | null;
  establishment: string | null;
  commercial_message: string | null;
  footer: string | null;
  is_rne: boolean;
  rne_number: string | null;
  fne_reference: string | null;
  fne_token: string | null;
  fne_balance_sticker: number | null;
  fne_warning: boolean;
  pdf_file_path: string | null;
  error_message: string | null;
  error_code: string | null;
  created_at: string;
  updated_at: string;
  sent_to_fne_at: string | null;
  certified_at: string | null;
  items: FactureItem[];
}

export interface FactureItemCreate {
  reference?: string | null;
  description: string;
  quantity: number;
  measurement_unit?: string | null;
  amount: number;
  discount?: number;
  taxes: TaxType[];
  custom_taxes?: CustomTax[];
}

export interface FactureCreate {
  client_id: string;
  invoice_type: InvoiceType;
  template: Template;
  payment_method: PaymentMethod;
  point_of_sale?: string | null;
  establishment?: string | null;
  commercial_message?: string | null;
  footer?: string | null;
  foreign_currency?: string | null;
  foreign_currency_rate?: number | null;
  is_rne?: boolean;
  rne_number?: string | null;
  discount?: number;
  items: FactureItemCreate[];
  custom_taxes?: CustomTax[];
}

export interface FactureListResponse {
  factures: Facture[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ExcelUploadResponse {
  facture_id: string;
  status: string;
  message: string;
  total_items: number;
  total_ht: number;
  total_ttc: number;
}

export interface CertificationResponse {
  success: boolean;
  facture_id: string;
  fne_reference: string | null;
  fne_token: string | null;
  qr_code_url: string | null;
  pdf_url: string | null;
  message: string;
  error: string | null;
}