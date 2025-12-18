/**
 * Page de gestion des clients
 * Liste, création, modification, suppression
 */
import { useEffect, useState } from 'react';
import { useClientStore } from '@/store/clientStore';
import { Users, Plus, Edit, Trash2, Search } from 'lucide-react';
import { Client, ClientCreate, ClientType } from '@/types/client';
import { toast } from 'react-toastify';

export default function ClientsPage() {
  const { clients, fetchClients, createClient, updateClient, deleteClient, isLoading } = useClientStore();
  const [searchTerm, setSearchTerm] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editingClient, setEditingClient] = useState<Client | null>(null);
  const [formData, setFormData] = useState<ClientCreate>({
    company_name: '',
    phone: '',
    email: '',
    ncc: '',
    rccm: '',
    client_type: 'B2C',
    address: '',
    city: '',
    country: 'Côte d\'Ivoire',
  });

  useEffect(() => {
    fetchClients({ page: 1, page_size: 100 });
  }, []);

  const handleOpenModal = (client?: Client) => {
    if (client) {
      setEditingClient(client);
      setFormData({
        company_name: client.company_name,
        phone: client.phone,
        email: client.email || '',
        ncc: client.ncc || '',
        rccm: client.rccm || '',
        client_type: client.client_type,
        address: client.address || '',
        city: client.city || '',
        country: client.country,
      });
    } else {
      setEditingClient(null);
      setFormData({
        company_name: '',
        phone: '',
        email: '',
        ncc: '',
        rccm: '',
        client_type: 'B2C',
        address: '',
        city: '',
        country: 'Côte d\'Ivoire',
      });
    }
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingClient) {
        await updateClient(editingClient.id, formData);
      } else {
        await createClient(formData);
      }
      setShowModal(false);
      fetchClients({ page: 1, page_size: 100 });
    } catch (error) {
      // Erreur gérée par le store
    }
  };

  const handleDelete = async (clientId: string) => {
    if (window.confirm('Voulez-vous vraiment supprimer ce client ?')) {
      try {
        await deleteClient(clientId);
        fetchClients({ page: 1, page_size: 100 });
      } catch (error) {
        // Erreur gérée par le store
      }
    }
  };

  const filteredClients = clients.filter(
    (client) =>
      client.company_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (client.ncc && client.ncc.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Clients
          </h1>
          <p className="text-gray-600 mt-1">
            Gérez vos clients pour la facturation
          </p>
        </div>

        <button
          onClick={() => handleOpenModal()}
          className="btn btn-primary flex items-center space-x-2"
        >
          <Plus className="w-4 h-4" />
          <span>Nouveau client</span>
        </button>
      </div>

      {/* Recherche */}
      <div className="bg-white rounded-lg shadow-md p-4">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Rechercher un client (nom ou NCC)..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="input pl-10"
          />
        </div>
      </div>

      {/* Liste des clients */}
      <div className="bg-white rounded-lg shadow-md">
        {isLoading ? (
          <div className="p-12 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="text-gray-500 mt-4">Chargement...</p>
          </div>
        ) : filteredClients.length === 0 ? (
          <div className="p-12 text-center">
            <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">Aucun client trouvé</p>
            <button
              onClick={() => handleOpenModal()}
              className="btn btn-primary mt-4"
            >
              Créer un client
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Nom
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    NCC
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Téléphone
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredClients.map((client) => (
                  <tr key={client.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <div>
                        <div className="text-sm font-medium text-gray-900">
                          {client.company_name}
                        </div>
                        {client.email && (
                          <div className="text-sm text-gray-500">
                            {client.email}
                          </div>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-900">
                        {client.ncc || 'N/A'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-600">
                        {client.phone}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                        {client.client_type}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <div className="flex space-x-3">
                        <button
                          onClick={() => handleOpenModal(client)}
                          className="text-blue-600 hover:text-blue-900"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(client.id)}
                          className="text-red-600 hover:text-red-900"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal Création/Édition */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <h3 className="text-lg font-bold mb-4">
              {editingClient ? 'Modifier le client' : 'Nouveau client'}
            </h3>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="label">Nom du client *</label>
                  <input
                    type="text"
                    className="input"
                    value={formData.company_name}
                    onChange={(e) => setFormData({ ...formData, company_name: e.target.value })}
                    required
                  />
                </div>

                <div>
                  <label className="label">Type de client *</label>
                  <select
                    className="input"
                    value={formData.client_type}
                    onChange={(e) => setFormData({ ...formData, client_type: e.target.value as ClientType })}
                    required
                  >
                    <option value="B2C">B2C - Particulier</option>
                    <option value="B2B">B2B - Entreprise</option>
                    <option value="B2G">B2G - Gouvernement</option>
                    <option value="B2F">B2F - International</option>
                  </select>
                </div>

                <div>
                  <label className="label">NCC {formData.client_type === 'B2B' && '*'}</label>
                  <input
                    type="text"
                    className="input"
                    value={formData.ncc || ''}
                    onChange={(e) => setFormData({ ...formData, ncc: e.target.value })}
                    required={formData.client_type === 'B2B'}
                  />
                </div>

                <div>
                  <label className="label">Téléphone *</label>
                  <input
                    type="tel"
                    className="input"
                    value={formData.phone}
                    onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                    required
                  />
                </div>

                <div>
                  <label className="label">Email</label>
                  <input
                    type="email"
                    className="input"
                    value={formData.email || ''}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  />
                </div>

                <div>
                  <label className="label">RCCM</label>
                  <input
                    type="text"
                    className="input"
                    value={formData.rccm || ''}
                    onChange={(e) => setFormData({ ...formData, rccm: e.target.value })}
                  />
                </div>
              </div>

              <div className="flex justify-end space-x-2 mt-6">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn btn-secondary"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={isLoading}
                >
                  {editingClient ? 'Modifier' : 'Créer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}