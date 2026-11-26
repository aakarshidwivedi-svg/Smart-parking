import React from 'react';
import { Slot } from '../types';
import { Zap, Accessibility, Star, Car, Lock, Check } from 'lucide-react';

interface SlotGridProps {
  slots: Slot[];
  selectedSlotId: number | null;
  onSelectSlot: (slot: Slot) => void;
  disabled?: boolean;
}

export const SlotGrid: React.FC<SlotGridProps> = ({
  slots,
  selectedSlotId,
  onSelectSlot,
  disabled = false
}) => {
  const getSlotIcon = (type: string) => {
    switch (type) {
      case 'ev':
        return <Zap className="w-3.5 h-3.5 text-cyan-600" />;
      case 'accessible':
        return <Accessibility className="w-3.5 h-3.5 text-blue-600" />;
      case 'vip':
        return <Star className="w-3.5 h-3.5 text-amber-500 fill-amber-500" />;
      default:
        return <Car className="w-3.5 h-3.5 text-slate-400" />;
    }
  };

  const getSlotBadge = (type: string) => {
    switch (type) {
      case 'ev':
        return <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-cyan-100 text-cyan-800 uppercase">EV 22kW</span>;
      case 'accessible':
        return <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-blue-100 text-blue-800 uppercase">Accessible</span>;
      case 'vip':
        return <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 uppercase">VIP Lounge</span>;
      default:
        return <span className="text-[9px] font-medium px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 uppercase">Regular</span>;
    }
  };

  return (
    <div className="space-y-4">
      
      {/* Legend Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-1.5">
            <span className="w-3 h-3 rounded-full bg-emerald-500"></span>
            <span className="font-semibold text-slate-700">Available</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-3 h-3 rounded-full bg-amber-500"></span>
            <span className="font-medium text-slate-600">Reserved</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-3 h-3 rounded-full bg-red-500"></span>
            <span className="font-medium text-slate-600">Occupied</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-3 h-3 rounded-full bg-brand-600"></span>
            <span className="font-semibold text-brand-600">Selected</span>
          </div>
        </div>

        <div className="flex items-center space-x-3 text-[11px] text-slate-500">
          <span className="flex items-center space-x-1"><Zap className="w-3 h-3 text-cyan-600" /> <span>EV Plug</span></span>
          <span className="flex items-center space-x-1"><Accessibility className="w-3 h-3 text-blue-600" /> <span>Accessible</span></span>
          <span className="flex items-center space-x-1"><Star className="w-3 h-3 text-amber-500" /> <span>VIP</span></span>
        </div>
      </div>

      {/* Grid of Slots */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3">
        {slots.map((slot) => {
          const isSelected = selectedSlotId === slot.id;
          const isAvailable = slot.status === 'available';
          const isOccupied = slot.status === 'occupied';
          const isReserved = slot.status === 'reserved';

          let cardStyle = "border-slate-200 bg-white text-slate-700 hover:border-slate-300";
          if (isSelected) {
            cardStyle = "border-brand-600 bg-brand-50/70 ring-2 ring-brand-500 shadow-md";
          } else if (isAvailable) {
            cardStyle = "border-emerald-200 bg-white hover:border-emerald-400 hover:shadow-sm cursor-pointer";
          } else if (isOccupied) {
            cardStyle = "border-red-100 bg-red-50/50 text-red-800 opacity-80 cursor-not-allowed";
          } else if (isReserved) {
            cardStyle = "border-amber-100 bg-amber-50/50 text-amber-800 opacity-80 cursor-not-allowed";
          }

          return (
            <div
              key={slot.id}
              onClick={() => {
                if (isAvailable && !disabled) {
                  onSelectSlot(slot);
                }
              }}
              className={`relative p-3.5 rounded-xl border transition-all duration-200 flex flex-col justify-between min-h-[110px] ${cardStyle}`}
            >
              {/* Top row */}
              <div className="flex items-center justify-between">
                <span className="font-extrabold text-sm tracking-tight text-navy-900">
                  {slot.slot_number}
                </span>
                <div className="flex items-center space-x-1">
                  {getSlotIcon(slot.slot_type)}
                  {isSelected && <Check className="w-4 h-4 text-brand-600 font-bold" />}
                </div>
              </div>

              {/* Middle row info */}
              <div className="my-1.5">
                {getSlotBadge(slot.slot_type)}
                {slot.current_vehicle && (
                  <p className="text-[10px] font-mono font-bold mt-1 text-slate-600 truncate">
                    {slot.current_vehicle}
                  </p>
                )}
              </div>

              {/* Bottom row status */}
              <div className="flex items-center justify-between pt-1 border-t border-slate-100/80 text-[10px]">
                <span className={`font-semibold capitalize ${
                  isAvailable ? 'text-emerald-600' : isOccupied ? 'text-red-600' : 'text-amber-600'
                }`}>
                  {slot.status}
                </span>
                {slot.sensor_id && (
                  <span className="font-mono text-slate-400 text-[9px]">
                    {slot.sensor_id.slice(-4)}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
