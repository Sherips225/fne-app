/**
 * Configuration Axios pour les appels API
 */
import axios, { AxiosError, AxiosInstance } from 'axios';
import { toast } from 'react-toastify';

// URL de base de l'API
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Créer l'instance Axios
const api: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 30000, // 30 secondes
  headers: {
    'Content-Type': 'application/json',
  },
});

// ==================== INTERCEPTEUR DE REQUÊTE ====================
api.interceptors.request.use(
  (config) => {
    // Récupérer le token JWT depuis localStorage
    const token = localStorage.getItem('access_token');
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// ==================== INTERCEPTEUR DE RÉPONSE ====================
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError) => {
    // Gestion des erreurs globales
    
    if (error.response) {
      const status = error.response.status;
      const data = error.response.data as any;
      
      switch (status) {
        case 401:
          // Non autorisé - rediriger vers login
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
          toast.error('Session expirée. Veuillez vous reconnecter.');
          break;
          
        case 403:
          toast.error('Accès refusé');
          break;
          
        case 404:
          toast.error('Ressource non trouvée');
          break;
          
        case 500:
          toast.error('Erreur serveur. Veuillez réessayer plus tard.');
          break;
          
        default:
          if (data?.detail) {
            toast.error(data.detail);
          } else if (data?.error) {
            toast.error(data.error);
          } else {
            toast.error('Une erreur est survenue');
          }
      }
    } else if (error.request) {
      // Pas de réponse du serveur
      toast.error('Impossible de contacter le serveur. Vérifiez votre connexion.');
    } else {
      toast.error('Erreur inattendue');
    }
    
    return Promise.reject(error);
  }
);

export default api;