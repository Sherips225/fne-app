/**
 * Page de gestion des factures
 * Liste, création, certification, téléchargement PDF
 */
import { useEffect, useState } from 'react';
import { useFactureStore } from '@/store/factureStore';
import { useClientStore } from '@/store/clientStore';
import { FileText, Plus, Upload, Download, CheckCircle, Filter } from 'lucide-react';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';
import { FactureStatus } from '@/types/facture';

export default function FacturesPage() {
  const { factures, fetchFactures, certifyFacture, downloadPDF, isLoading, isCertifying } = useFactureStore();
  const { fetchClients } = useClientStore();
  const [statusFilter, setStatusFilter] = useState<FactureStatus | ''>('');
  const [showUploadModal, setShowUploadModal] = useState(false);

  useEffect(() => {
    // Charger les factures et clients au montage
    fetchFactures({ page: 1, page_size: 50 });
    fetchClients({ page: 1, page_size: 100 });
  }, []);

  const handleCertify = async (factureId: string) => {
    if (window.confirm('Voulez-vous certifier cette facture auprès de l\'API FNE ?')) {
      try {
        await certifyFacture(factureId);
      } catch (error) {
        // Erreur gérée par le store
      }
    }
  };

  const handleDownloadPDF = async (factureId: string) => {
    try {
      await downloadPDF(factureId);
    } catch (error) {
      // Erreur gérée par le store
    }
  };

  const filteredFactures = statusFilter
    ? factures.filter(f => f.status === statusFilter)
    : factures;

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Factures
          </h1>
          <p className="text-gray-600 mt-1">
            Gérez vos factures et certifiez-les via l'API FNE
          </p>
        </div>

        <div className="flex space-x-3">
          <button
            onClick={() => setShowUploadModal(true)}
            className="btn bg-secondary-600 text-white hover:bg-secondary-700 flex items-center space-x-2"
          >
            <Upload className="w-4 h-4" />
            <span>Importer Excel</span>
          </button>

          <button
            onClick={() => alert('Fonctionnalité de création manuelle à implémenter')}
            className="btn btn-primary flex items-center space-x-2"
          >
            <Plus className="w-4 h-4" />
            <span>Nouvelle facture</span>
          </button>
        </div>
      </div>

      {/* Filtres */}
      <div className="bg-white rounded-lg shadow-md p-4">
        <div className="flex items-center space-x-4">
          <Filter className="w-5 h-5 text-gray-500" />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as FactureStatus | '')}
            className="input max-w-xs"
          >
            <option value="">Tous les statuts</option>
            <option value="BROUILLON">Brouillon</option>
            <option value="ENVOYÉE">Envoyée</option>
            <option value="CERTIFIÉE">Certifiée</option>
            <option value="REJETÉE">Rejetée</option>
          </select>

          <div className="text-sm text-gray-600">
            {filteredFactures.length} facture(s)
          </div>
        </div>
      </div>

      {/* Liste des factures */}
      <div className="bg-white rounded-lg shadow-md">
        {isLoading ? (
          <div className="p-12 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="text-gray-500 mt-4">Chargement...</p>
          </div>
        ) : filteredFactures.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">Aucune facture trouvée</p>
            <p className="text-sm text-gray-400 mt-2">
              {statusFilter
                ? `Aucune facture avec le statut "${statusFilter}"`
                : 'Créez votre première facture'}
            </p>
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
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Montant TTC
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Statut
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredFactures.map((facture) => (
                  <tr key={facture.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm font-medium text-gray-900">
                        {facture.fne_reference || 'En attente'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-600">
                        {format(new Date(facture.created_at), 'dd/MM/yyyy HH:mm', { locale: fr })}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-600">
                        {facture.invoice_type === 'sale' ? 'Vente' : 'Achat'} - {facture.template}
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
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <div className="flex space-x-2">
                        {facture.status === 'BROUILLON' && (
                          <button
                            onClick={() => handleCertify(facture.id)}
                            disabled={isCertifying}
                            className="text-primary-600 hover:text-primary-900 font-medium flex items-center space-x-1"
                          >
                            <CheckCircle className="w-4 h-4" />
                            <span>Certifier</span>
                          </button>
                        )}

                        {facture.status === 'CERTIFIÉE' && facture.pdf_file_path && (
                          <button
                            onClick={() => handleDownloadPDF(facture.id)}
                            className="text-blue-600 hover:text-blue-900 font-medium flex items-center space-x-1"
                          >
                            <Download className="w-4 h-4" />
                            <span>PDF</span>
                          </button>
                        )}

                        {facture.status === 'REJETÉE' && (
                          <span className="text-red-600 text-xs">
                            {facture.error_message}
                          </span>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal Upload Excel (simplifié) */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-bold mb-4">Importer un fichier Excel</h3>
            <p className="text-sm text-gray-600 mb-4">
              Fonctionnalité d'upload Excel à implémenter
            </p>
            <div className="flex justify-end space-x-2">
              <button
                onClick={() => setShowUploadModal(false)}
                className="btn btn-secondary"
              >
                Fermer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}