import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import { Facility, Sensor } from '../types';
import { MapPin, Shield, Layers, Radio, Activity, Lock, ArrowRight, Info } from 'lucide-react';

interface AdminMapViewProps {
  facilities: Facility[];
  sensors?: Sensor[];
  onSelectFacility?: (id: number) => void;
}

export const AdminMapView: React.FC<AdminMapViewProps> = ({
  facilities,
  sensors = [],
  onSelectFacility,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersRef = useRef<{ [id: number]: L.Marker }>({});
  const [selectedFacility, setSelectedFacility] = useState<Facility | null>(facilities[0] || null);

  useEffect(() => {
    if (!mapContainerRef.current) return;

    if (!mapInstanceRef.current) {
      const map = L.map(mapContainerRef.current, {
        center: [20.5937, 78.9629],
        zoom: 5,
        zoomControl: true,
      });

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 19,
      }).addTo(map);

      mapInstanceRef.current = map;
    }

    const map = mapInstanceRef.current;

    // Clear existing markers
    Object.values(markersRef.current).forEach((marker) => marker.remove());
    markersRef.current = {};

    facilities.forEach((f) => {
      if (!f.latitude || !f.longitude) return;

      const occPercent = Math.round(((f.total_slots - f.available_slots) / f.total_slots) * 100);
      const isSelected = selectedFacility?.id === f.id;

      const statusColor = occPercent > 80 ? '#ef4444' : occPercent > 50 ? '#f59e0b' : '#10b981';

      const customIcon = L.divIcon({
        className: 'admin-leaflet-marker',
        html: `
          <div style="
            display: flex;
            flex-direction: column;
            align-items: center;
            background: #0f172a;
            color: #ffffff;
            padding: 6px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 800;
            font-family: inherit;
            box-shadow: 0 4px 16px rgba(0,0,0,0.4);
            border: 2px solid ${isSelected ? '#3b82f6' : statusColor};
            transform: translate(-50%, -50%);
            cursor: pointer;
            text-align: center;
          ">
            <div style="display: flex; align-items: center; gap: 4px;">
              <span style="width: 7px; height: 7px; border-radius: 50%; background: ${statusColor};"></span>
              <span>${f.name.split(' ')[0]}</span>
            </div>
            <div style="font-size: 10px; color: ${statusColor}; font-weight: 700; margin-top: 2px;">
              ${occPercent}% Occupied
            </div>
          </div>
        `,
        iconSize: [110, 42],
        iconAnchor: [55, 21],
      });

      const marker = L.marker([f.latitude, f.longitude], { icon: customIcon }).addTo(map);

      marker.on('click', () => {
        setSelectedFacility(f);
        map.setView([f.latitude, f.longitude], 14, { animate: true });
      });

      markersRef.current[f.id] = marker;
    });

  }, [facilities, selectedFacility]);

  const facilitySensors = selectedFacility
    ? sensors.filter((s) => s.facility_id === selectedFacility.id)
    : [];

  return (
    <div className="space-y-4">
      {/* Top Banner & Control */}
      <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 flex items-center space-x-2">
            <Activity className="w-5 h-5 text-blue-600" />
            <span>National Mobility Infrastructure Telemetry Map</span>
          </h3>
          <p className="text-xs text-slate-500">
            Real-time geospatial monitoring of multi-metro parking hubs, gates, and ultrasonic mesh nodes.
          </p>
        </div>

        {/* Quick Facility Switcher */}
        <div className="flex flex-wrap gap-2 text-xs">
          {facilities.map((f) => (
            <button
              key={f.id}
              onClick={() => {
                setSelectedFacility(f);
                if (mapInstanceRef.current && f.latitude && f.longitude) {
                  mapInstanceRef.current.setView([f.latitude, f.longitude], 14, { animate: true });
                }
              }}
              className={`px-3 py-1.5 rounded-xl font-bold transition-all ${
                selectedFacility?.id === f.id
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {f.city} Hub
            </button>
          ))}
        </div>
      </div>

      {/* Main Grid: Map (8 cols) + Facility Telemetry Drawer (4 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Leaflet Map Container (8 cols) */}
        <div className="lg:col-span-8 bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden flex flex-col">
          <div 
            ref={mapContainerRef} 
            className="w-full h-[480px] bg-slate-100 relative z-0"
            style={{ minHeight: '480px' }}
          />

          <div className="px-4 py-2.5 bg-slate-50 border-t border-slate-200 flex items-center justify-between text-[11px] text-slate-500">
            <span className="flex items-center space-x-1.5">
              <Info className="w-3.5 h-3.5 text-blue-600" />
              <span>Simulated Demo Coordinates • Live OpenStreetMap Tile Delivery • Click marker to focus hub</span>
            </span>
            <div className="flex items-center space-x-3 font-semibold">
              <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-emerald-700"></span> <span>Normal (&lt;50%)</span></span>
              <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-amber-500"></span> <span>Moderate (&lt;80%)</span></span>
              <span className="flex items-center space-x-1"><span className="w-2 h-2 rounded-full bg-rose-500"></span> <span>Peak (&gt;80%)</span></span>
            </div>
          </div>
        </div>

        {/* Selected Hub Telemetry Inspector (4 cols) */}
        <div className="lg:col-span-4">
          {selectedFacility ? (
            <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-4">
              <div className="border-b border-slate-100 pb-3">
                <span className="text-[10px] font-extrabold uppercase tracking-wider text-blue-600">
                  {selectedFacility.city} Operations Hub
                </span>
                <h4 className="text-base font-bold text-slate-900 mt-0.5">
                  {selectedFacility.name}
                </h4>
                <p className="text-xs text-slate-500">{selectedFacility.address}</p>
              </div>

              {/* Occupancy Progress */}
              <div className="space-y-1.5">
                <div className="flex justify-between text-xs font-bold text-slate-700">
                  <span>Hub Occupancy</span>
                  <span className="text-blue-600">
                    {selectedFacility.total_slots - selectedFacility.available_slots} / {selectedFacility.total_slots} Bays ({Math.round(((selectedFacility.total_slots - selectedFacility.available_slots) / selectedFacility.total_slots) * 100)}%)
                  </span>
                </div>
                <div className="w-full bg-slate-100 h-2.5 rounded-full overflow-hidden">
                  <div
                    className="bg-blue-600 h-full rounded-full transition-all duration-500"
                    style={{ width: `${Math.round(((selectedFacility.total_slots - selectedFacility.available_slots) / selectedFacility.total_slots) * 100)}%` }}
                  ></div>
                </div>
              </div>

              {/* Hardware Telemetry Counters */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <div className="text-[10px] font-bold uppercase text-slate-400">Gate 1 (Entry)</div>
                  <div className="font-bold text-emerald-700 flex items-center space-x-1 mt-0.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-700 animate-pulse"></span>
                    <span>ONLINE / UNLOCKED</span>
                  </div>
                  <div className="text-[10px] text-slate-500 mt-1">Mutex Sync: Active</div>
                </div>

                <div className="p-3 bg-slate-50 rounded-xl border border-slate-100">
                  <div className="text-[10px] font-bold uppercase text-slate-400">Gate 2 (Exit)</div>
                  <div className="font-bold text-emerald-700 flex items-center space-x-1 mt-0.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-700 animate-pulse"></span>
                    <span>ONLINE / UNLOCKED</span>
                  </div>
                  <div className="text-[10px] text-slate-500 mt-1">Toll Engine: Ready</div>
                </div>
              </div>

              {/* IoT Sensor Mesh Stats */}
              <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-100 space-y-2 text-xs">
                <div className="flex items-center justify-between font-bold text-slate-700">
                  <span className="flex items-center space-x-1.5">
                    <Radio className="w-4 h-4 text-indigo-600" />
                    <span>Ultrasonic Sensors</span>
                  </span>
                  <span className="text-emerald-700 font-bold">{selectedFacility.total_slots} Active Nodes</span>
                </div>
                <div className="text-[11px] text-slate-500">
                  High-frequency distance telemetry (&lt;50cm: Occupied, &gt;150cm: Free).
                </div>
              </div>

              {onSelectFacility && (
                <button
                  onClick={() => onSelectFacility(selectedFacility.id)}
                  className="w-full py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-all shadow-sm flex items-center justify-center space-x-2"
                >
                  <span>Inspect Live Bay Grid</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          ) : (
            <div className="p-8 text-center bg-white rounded-2xl border border-slate-200 text-slate-400 text-xs">
              Select a facility pin to inspect operational telemetry.
            </div>
          )}
        </div>

      </div>
    </div>
  );
};
