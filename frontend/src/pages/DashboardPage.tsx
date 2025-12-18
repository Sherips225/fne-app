/**
 * Page du tableau de bord
 * Affiche statistiques et dernières factures
 */
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { useFactureStore } from '@/store/factureStore';
import { FileText, CheckCircle, AlertCircle, Clock, TrendingUp } from 'lucide-react';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { factures, fetchFactures, isLoading } = useFactureStore();
  const [stats, setStats] = useState({
    total: 0,
    certifiees: 0,
    brouillon: 0,
    rejetees: 0,
  });

  useEffect(() => {
    // Charger les factures récentes
    fetchFactures({ page: 1, page_size: 10 });
  }, []);

  useEffect(() => {
    // Calculer les statistiques
    if (factures.length > 0) {
      setStats({
        total: factures.length,
        certifiees: factures.filter(f => f.status === 'CERTIFIÉE').length,
        brouillon: factures.filter(f => f.status === 'BROUILLON').length,
        rejetees: factures.filter(f => f.status === 'REJETÉE').length,
      });
    }
  }, [factures]);

  const statCards = [
    {
      title: 'Total Factures',
      value: stats.total,
      icon: FileText,
      color: 'bg-blue-500',
      textColor: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      title: 'Certifiées',
      value: stats.certifiees,
      icon: CheckCircle,
      color: 'bg-green-500',
      textColor: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      title: 'Brouillons',
      value: stats.brouillon,
      icon: Clock,
      color: 'bg-yellow-500',
      textColor: 'text-yellow-600',
      bgColor: 'bg-yellow-50',
    },
    {
      title: 'Rejetées',
      value: stats.rejetees,
      icon: AlertCircle,
      color: 'bg-red-500',
      textColor: 'text-red-600',
      bgColor: 'bg-red-50',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Bienvenue */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h1 className="text-2xl font-bold text-gray-900">
          Bienvenue, {user?.full_name} ! 👋
        </h1>
        <p className="text-gray-600 mt-2">
          {user?.company_name} - NCC: {user?.company_ncc}
        </p>
        <p className="text-sm text-gray-500 mt-1">
          Environnement: <span className="font-medium text-primary-600">{user?.fne_environment?.toUpperCase()}</span>
        </p>
      </div>

      {/* Statistiques */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.title}
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 font-medium">
                    {stat.title}
                  </p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">
                    {stat.value}
                  </p>
                </div>
                <div className={`${stat.bgColor} p-3 rounded-lg`}>
                  <Icon className={`w-6 h-6 ${stat.textColor}`} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Dernières factures */}
      <div className="bg-white rounded-lg shadow-md">
        <div className="p-6 border-b border-gray-200 flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-900">
            Dernières factures
          </h2>
          <button
            onClick={() => navigate('/factures')}
            className="text-sm text-primary-600 hover:text-primary-700 font-medium"
          >
            Voir tout →
          </button>
        </div>

        {isLoading ? (
          <div className="p-12 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="text-gray-500 mt-4">Chargement...</p>
          </div>
        ) : factures.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">Aucune facture pour le moment</p>
            <button
              onClick={() => navigate('/factures')}
              className="btn btn-primary mt-4"
            >
              Créer une facture
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Référence FNE
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Montant TTC
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Statut
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {factures.slice(0, 5).map((facture) => (
                  <tr
                    key={facture.id}
                    className="hover:bg-gray-50 cursor-pointer"
                    onClick={() => navigate('/factures')}
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm font-medium text-gray-900">
                        {facture.fne_reference || 'N/A'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-600">
                        {format(new Date(facture.created_at), 'dd MMM yyyy', { locale: fr })}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm font-medium text-gray-900">
                        {facture.total_ttc.toLocaleString()} FCFA
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-3 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          facture.status === 'CERTIFIÉE'
                            ? 'bg-green-100 text-green-800'
                            : facture.status === 'BROUILLON'
                            ? 'bg-yellow-100 text-yellow-800'
                            : facture.status === 'REJETÉE'
                            ? 'bg-red-100 text-red-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {facture.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}