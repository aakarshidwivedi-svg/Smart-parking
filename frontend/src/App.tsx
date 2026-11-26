import React, { useState } from 'react';
import { StaticNavbar, type Page } from './components/StaticNavbar';
import { Footer } from './components/Footer';
import { LandingPage } from './pages/LandingPage';
import { FindParking } from './pages/FindParking';
import { OSLabOverview } from './pages/OSLabOverview';
import { demoFacilities } from './data/demoFacilities';

const MainApp: React.FC = () => {
  const [currentPage, setCurrentPage] = useState<Page>('landing');
  const [initialCity, setInitialCity] = useState('all');

  const navigateTo = (page: Page) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const exploreCity = (city: string) => {
    setInitialCity(city);
    navigateTo('find-parking');
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans antialiased selection:bg-blue-600 selection:text-white">
      <StaticNavbar
        currentPage={currentPage}
        onNavigate={navigateTo}
      />

      <main className="flex-1">
        {currentPage === 'landing' && (
          <LandingPage
            facilities={demoFacilities}
            onExplore={exploreCity}
            onOpenOsLab={() => navigateTo('os-lab')}
          />
        )}

        {currentPage === 'find-parking' && (
          <FindParking initialCity={initialCity} />
        )}

        {currentPage === 'os-lab' && (
          <OSLabOverview />
        )}
      </main>

      <Footer />
    </div>
  );
};

export default function App() {
  return <MainApp />;
}
