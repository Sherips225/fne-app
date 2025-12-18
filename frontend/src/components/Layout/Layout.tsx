/**
 * Layout principal de l'application
 * Contient Navbar, Sidebar et zone de contenu
 */
import { Outlet } from 'react-router-dom';
import Navbar from './Navbar';
import Sidebar from './Sidebar';

export default function Layout() {
  return (
    <div className="min-h-screen bg-gray-100">
      {/* Navbar en haut */}
      <Navbar />

      <div className="flex">
        {/* Sidebar à gauche */}
        <Sidebar />

        {/* Zone de contenu principale */}
        <main className="flex-1 p-6 ml-64 mt-16">
          <div className="max-w-7xl mx-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}