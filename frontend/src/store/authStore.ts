/**
 * Store Zustand pour l'authentification
 */
import { create } from 'zustand';
import { User, LoginRequest, RegisterRequest } from '@/types/user';
import authService from '@/services/authService';
import { toast } from 'react-toastify';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  // Actions
  login: (credentials: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => Promise<void>;
  checkAuth: () => void;
  setUser: (user: User | null) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: authService.getCurrentUser(),
  isAuthenticated: authService.isAuthenticated(),
  isLoading: false,
  error: null,

  /**
   * Connexion
   */
  login: async (credentials: LoginRequest) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await authService.login(credentials);
      set({
        user: response.user,
        isAuthenticated: true,
        isLoading: false,
      });
      toast.success(`Bienvenue ${response.user.full_name} !`);
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur de connexion';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Inscription
   */
  register: async (data: RegisterRequest) => {
    set({ isLoading: true, error: null });
    
    try {
      await authService.register(data);
      set({ isLoading: false });
      toast.success('Inscription réussie ! Vous pouvez maintenant vous connecter.');
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Erreur lors de l\'inscription';
      set({ error: errorMsg, isLoading: false });
      throw error;
    }
  },

  /**
   * Déconnexion
   */
  logout: async () => {
    try {
      await authService.logout();
      set({
        user: null,
        isAuthenticated: false,
      });
      toast.info('Déconnexion réussie');
    } catch (error) {
      // Continuer même en cas d'erreur
      set({
        user: null,
        isAuthenticated: false,
      });
    }
  },

  /**
   * Vérifier l'authentification au chargement
   */
  checkAuth: () => {
    const user = authService.getCurrentUser();
    const isAuthenticated = authService.isAuthenticated();
    
    set({
      user,
      isAuthenticated,
    });
  },

  /**
   * Définir l'utilisateur
   */
  setUser: (user: User | null) => {
    set({ user });
  },
}));