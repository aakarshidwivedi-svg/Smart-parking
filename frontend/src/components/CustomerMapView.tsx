import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import { Facility } from '../types';
import { MapPin, Navigation, Zap, Shield, IndianRupee, Eye, Info } from 'lucide-react';

interface CustomerMapViewProps {
  facilities: Facility[];
  selectedFacilityId?: number | null;
  onSelectFacility: (id: number) => void;
}

export const CustomerMapView: React.FC<CustomerMapViewProps> = ({
  facilities,
  selectedFacilityId,
  onSelectFacility,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersRef = useRef<{ [id: number]: L.Marker }>({});
  const [activeCity, setActiveCity] = useState<string>('all');

  useEffect(() => {
    if (!mapContainerRef.current) return;

    // Initialize Map if not already created
    if (!mapInstanceRef.current) {
      const map = L.map(mapContainerRef.current, {
        center: [20.5937, 78.9629], // Center of India
        zoom: 5,
        zoomControl: true,
      });

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19,
      }).addTo(map);

      mapInstanceRef.current = map;
    }

    const map = mapInstanceRef.current;

    // Clear existing markers
    Object.values(markersRef.current).forEach((marker) => marker.remove());
    markersRef.current = {};

    // Add markers for all facilities
    facilities.forEach((f) => {
      if (!f.latitude || !f.longitude) return;

      const isHighAvail = f.available_slots > 5;
      const isLowAvail = f.available_slots > 0 && f.available_slots <= 5;
      const isSelected = selectedFacilityId === f.id;

      const badgeColor = isHighAvail ? '#059669' : isLowAvail ? '#d97706' : '#dc2626';

      const customIcon = L.divIcon({
        className: 'custom-leaflet-marker',
        html: `
          <div style="
            display: flex;
            align-items: center;
            background: ${isSelected ? '#2563eb' : '#0f172a'};
            color: #ffffff;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 800;
            font-family: inherit;
            box-shadow: 0 4px 14px rgba(0,0,0,0.35);
            border: 2px solid ${isSelected ? '#60a5fa' : '#ffffff'};
            transform: translate(-50%, -50%);
            cursor: pointer;
            white-space: nowrap;
          ">
            <span style="
              width: 8px;
              height: 8px;
              border-radius: 50%;
              background: ${badgeColor};
              margin-right: 6px;
              display: inline-block;
            "></span>
            <span>₹${f.base_hourly_rate || f.hourly_rate}/h</span>
          </div>
        `,
        iconSize: [80, 30],
        iconAnchor: [40, 15],
      });

      const marker = L.marker([f.latitude, f.longitude], { icon: customIcon }).addTo(map);

      // Popup Content
      const popupHtml = `
        <div style="font-family: inherit; width: 240px; padding: 2px;">
          <div style="font-size: 10px; font-weight: 800; color: #2563eb; text-transform: uppercase; margin-bottom: 2px;">
            ${f.city} Mobility Hub
          </div>
          <div style="font-size: 14px; font-weight: 800; color: #0f172a; margin-bottom: 4px; line-height: 1.2;">
            ${f.name}
          </div>
          <div style="font-size: 11px; color: #64748b; margin-bottom: 8px;">
            ${f.address}
          </div>
          <div style="display: flex; justify-content: space-between; align-items: center; background: #f8fafc; padding: 6px 8px; border-radius: 8px; margin-bottom: 8px; border: 1px solid #e2e8f0;">
            <div>
              <span style="font-size: 10px; color: #64748b; text-transform: uppercase; font-weight: 700;">Rate</span>
              <div style="font-size: 12px; font-weight: 800; color: #0f172a;">₹${f.base_hourly_rate || f.hourly_rate}/hr</div>
            </div>
            <div style="text-align: right;">
              <span style="font-size: 10px; color: #64748b; text-transform: uppercase; font-weight: 700;">Available</span>
              <div style="font-size: 12px; font-weight: 800; color: #059669;">${f.available_slots} / ${f.total_slots} Bays</div>
            </div>
          </div>
          <button 
            id="book-btn-${f.id}" 
            style="
              width: 100%;
              background: #2563eb;
              color: #ffffff;
              border: none;
              padding: 8px 12px;
              border-radius: 8px;
              font-size: 12px;
              font-weight: 700;
              cursor: pointer;
              box-shadow: 0 2px 6px rgba(37,99,235,0.3);
            "
          >
            Select Bay & Book
          </button>
        </div>
      `;

      marker.bindPopup(popupHtml);

      marker.on('popupopen', () => {
        const btn = document.getElementById(`book-btn-${f.id}`);
        if (btn) {
          btn.onclick = () => onSelectFacility(f.id);
        }
      });

      marker.on('click', () => {
        map.setView([f.latitude, f.longitude], 15, { animate: true });
      });

      markersRef.current[f.id] = marker;
    });

    // If a facility is selected, center on it
    if (selectedFacilityId && markersRef.current[selectedFacilityId]) {
      const fac = facilities.find((x) => x.id === selectedFacilityId);
      if (fac) {
        map.setView([fac.latitude, fac.longitude], 15, { animate: true });
        markersRef.current[selectedFacilityId].openPopup();
      }
    }
  }, [facilities, selectedFacilityId]);

  const handleCityJump = (cityName: string, coords: [number, number], zoom: number) => {
    setActiveCity(cityName);
    if (mapInstanceRef.current) {
      mapInstanceRef.current.setView(coords, zoom, { animate: true });
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden flex flex-col">
      {/* Map Top Bar with City Jump Buttons & Disclaimer */}
      <div className="p-3 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center space-x-2">
          <MapPin className="w-4 h-4 text-blue-600" />
          <span className="text-xs font-bold text-slate-800 uppercase tracking-wider">
            Live OpenStreetMap Geospatial Hubs
          </span>
        </div>

        {/* Metro Quick Jumps */}
        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          <button
            onClick={() => handleCityJump('all', [20.5937, 78.9629], 5)}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeCity === 'all'
                ? 'bg-slate-900 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            All India
          </button>
          <button
            onClick={() => handleCityJump('Mumbai', [19.0657, 72.8688], 15)}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeCity === 'Mumbai'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            Mumbai (BKC)
          </button>
          <button
            onClick={() => handleCityJump('Bangalore', [12.9784, 77.6408], 15)}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeCity === 'Bangalore'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            Bengaluru (Indiranagar)
          </button>
          <button
            onClick={() => handleCityJump('Delhi', [28.6315, 77.2167], 15)}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeCity === 'Delhi'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            Delhi (CP)
          </button>
          <button
            onClick={() => handleCityJump('Gurgaon', [28.4952, 77.0895], 15)}
            className={`px-2.5 py-1 rounded-lg font-semibold transition-all ${
              activeCity === 'Gurgaon'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            Gurugram (Cyber City)
          </button>
        </div>
      </div>

      {/* Map Container Element */}
      <div 
        ref={mapContainerRef} 
        className="w-full h-[520px] bg-slate-100 relative z-0"
        style={{ minHeight: '520px' }}
      />

      {/* Footer Disclaimer */}
      <div className="px-4 py-2 bg-slate-50 border-t border-slate-200 flex flex-wrap items-center justify-between text-[11px] text-slate-500">
        <span className="flex items-center space-x-1.5">
          <Info className="w-3.5 h-3.5 text-blue-600" />
          <span>Real OpenStreetMap tiles. Seeded facility coordinates for demonstration. Click any pin to inspect slots and book.</span>
        </span>
        <div className="flex items-center space-x-3 font-semibold">
          <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-emerald-700"></span> <span>Available</span></span>
          <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-amber-500"></span> <span>Filling Fast</span></span>
          <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-rose-500"></span> <span>Full</span></span>
        </div>
      </div>
    </div>
  );
};
