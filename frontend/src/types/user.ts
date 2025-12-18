/**
 * Types TypeScript pour User
 */

export interface User {
  id: string;
  email: string;
  full_name: string;
  company_name: string;
  company_ncc: string;
  fne_environment: 'test' | 'production';
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  last_login_at: string | null;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
  company_name: string;
  company_ncc: string;
}

export interface LoginResponse {
  user: User;
  access_token: string;
  token_type: string;
}

export interface ApiKeyFNEUpdate {
  api_key_fne: string;
  fne_environment: 'test' | 'production';
}

export interface PasswordChange {
  current_password: string;
  new_password: string;
}