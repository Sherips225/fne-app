/**
 * Menu latéral de navigation
 */
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, FileText, Users, Settings } from 'lucide-react';

const menuItems = [
  {
    to: '/dashboard',
    icon: LayoutDashboard,
    label: 'Tableau de bord',
  },
  {
    to: '/factures',
    icon: FileText,
    label: 'Factures',
  },
  {
    to: '/clients',
    icon: Users,
    label: 'Clients',
  },
  {
    to: '/settings',
    icon: Settings,
    label: 'Paramètres',
  },
];

export default function Sidebar() {
  return (
    <aside className="fixed left-0 top-16 h-[calc(100vh-4rem)] w-64 bg-white shadow-lg border-r border-gray-200">
      <nav className="p-4 space-y-2">
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
                  isActive
                    ? 'bg-primary-50 text-primary-700 font-medium'
                    : 'text-gray-700 hover:bg-gray-100'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Info version */}
      <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200">
        <p className="text-xs text-gray-500 text-center">
          Version 1.0.0
        </p>
        <p className="text-xs text-gray-400 text-center mt-1">
          © 2025 DGI Côte d'Ivoire
        </p>
      </div>
    </aside>
  );
}