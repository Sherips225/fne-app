/**
 * Page des paramètres utilisateur
 * Configuration profil et API KEY FNE
 */
import { useState } from 'react';
import { useAuthStore } from '@/store/authStore';
import { Settings, Key, User, Save } from 'lucide-react';
import { toast } from 'react-toastify';
import api from '@/services/api';

export default function SettingsPage() {
  const { user, setUser } = useAuthStore();
  const [activeTab, setActiveTab] = useState<'profile' | 'api'>('profile');
  const [isLoading, setIsLoading] = useState(false);

  // Formulaire API KEY
  const [apiKeyData, setApiKeyData] = useState({
    api_key_fne: '',
    fne_environment: user?.fne_environment || 'test',
  });

  const handleUpdateApiKey = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      await api.put('/users/me/api-key-fne', apiKeyData);
      
      // Mettre à jour l'utilisateur local
      if (user) {
        setUser({
          ...user,
          fne_environment: apiKeyData.fne_environment as 'test' | 'production',
        });
      }

      toast.success('API KEY FNE mise à jour avec succès');
      setApiKeyData({ ...apiKeyData, api_key_fne: '' });
    } catch (error) {
      // Erreur gérée par l'intercepteur
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Paramètres
        </h1>
        <p className="text-gray-600 mt-1">
          Gérez votre profil et la configuration FNE
        </p>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow-md">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6" aria-label="Tabs">
            <button
              onClick={() => setActiveTab('profile')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'profile'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <User className="w-4 h-4" />
                <span>Profil</span>
              </div>
            </button>

            <button
              onClick={() => setActiveTab('api')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'api'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <Key className="w-4 h-4" />
                <span>API KEY FNE</span>
              </div>
            </button>
          </nav>
        </div>

        {/* Contenu des tabs */}
        <div className="p-6">
          {activeTab === 'profile' && (
            <div className="space-y-6">
              <h3 className="text-lg font-medium text-gray-900">
                Informations du profil
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="label">Nom complet</label>
                  <input
                    type="text"
                    className="input"
                    value={user?.full_name || ''}
                    disabled
                  />
                </div>

                <div>
                  <label className="label">Email</label>
                  <input
                    type="email"
                    className="input"
                    value={user?.email || ''}
                    disabled
                  />
                </div>

                <div>
                  <label className="label">Nom de l'entreprise</label>
                  <input
                    type="text"
                    className="input"
                    value={user?.company_name || ''}
                    disabled
                  />
                </div>

                <div>
                  <label className="label">NCC de l'entreprise</label>
                  <input
                    type="text"
                    className="input"
                    value={user?.company_ncc || ''}
                    disabled
                  />
                </div>
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <p className="text-sm text-blue-800">
                  <strong>Note :</strong> Pour modifier ces informations, veuillez contacter l'administrateur.
                </p>
              </div>
            </div>
          )}

          {activeTab === 'api' && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-medium text-gray-900">
                  Configuration API FNE
                </h3>
                <p className="text-sm text-gray-600 mt-1">
                  Configurez votre clé API pour la certification des factures auprès de la DGI
                </p>
              </div>

              <form onSubmit={handleUpdateApiKey} className="space-y-6">
                <div>
                  <label className="label">Environnement FNE</label>
                  <select
                    className="input"
                    value={apiKeyData.fne_environment}
                    onChange={(e) => setApiKeyData({ ...apiKeyData, fne_environment: e.target.value })}
                    required
                  >
                    <option value="test">Test</option>
                    <option value="production">Production</option>
                  </select>
                  <p className="text-xs text-gray-500 mt-1">
                    Environnement actuel: <span className="font-medium">{user?.fne_environment?.toUpperCase()}</span>
                  </p>
                </div>

                <div>
                  <label className="label">API KEY FNE</label>
                  <input
                    type="password"
                    className="input font-mono"
                    value={apiKeyData.api_key_fne}
                    onChange={(e) => setApiKeyData({ ...apiKeyData, api_key_fne: e.target.value })}
                    placeholder="kAF01gEM40r1Uz5WLJn5lxAnGMwVjCME"
                    required
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Clé API fournie par la DGI après validation de votre intégration
                  </p>
                </div>

                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <h4 className="text-sm font-medium text-yellow-900 mb-2">
                    ⚠️ Sécurité
                  </h4>
                  <ul className="text-xs text-yellow-800 space-y-1 list-disc list-inside">
                    <li>Votre API KEY est chiffrée et stockée en toute sécurité</li>
                    <li>Ne partagez jamais votre clé API avec des tiers</li>
                    <li>Utilisez l'environnement TEST pour vos tests</li>
                    <li>Basculez en PRODUCTION uniquement après validation DGI</li>
                  </ul>
                </div>

                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="text-sm font-medium text-blue-900 mb-2">
                    📚 Comment obtenir votre API KEY ?
                  </h4>
                  <ol className="text-xs text-blue-800 space-y-1 list-decimal list-inside">
                    <li>Inscrivez-vous sur http://54.247.95.108</li>
                    <li>Effectuez les tests d'intégration</li>
                    <li>Envoyez vos spécimens à support.fne@dgi.gouv.ci</li>
                    <li>La DGI valide et vous fournit votre API KEY</li>
                  </ol>
                </div>

                <button
                  type="submit"
                  className="btn btn-primary flex items-center space-x-2"
                  disabled={isLoading}
                >
                  <Save className="w-4 h-4" />
                  <span>{isLoading ? 'Enregistrement...' : 'Enregistrer l\'API KEY'}</span>
                </button>
              </form>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}