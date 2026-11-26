import React, { useState } from 'react';
import { X, ShieldCheck, CreditCard, Smartphone, CheckCircle2, AlertCircle, Sparkles } from 'lucide-react';
import { api } from '../api/client';

interface PaymentModalProps {
  isOpen?: boolean;
  onClose: () => void;
  amount: number;
  reservationId?: number;
  facilityName?: string;
  slotNumber?: string;
  durationHours?: number;
  onSuccess: (payment: any) => void;
}

export const PaymentModal: React.FC<PaymentModalProps> = ({
  isOpen = true,
  onClose,
  amount,
  reservationId,
  facilityName = "ParkFlow Mobility Hub",
  slotNumber,
  durationHours = 2,
  onSuccess
}) => {
  const [method, setMethod] = useState<'upi' | 'card' | 'netbanking'>('upi');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handlePay = async (simulateFailure: boolean = false) => {
    setLoading(true);
    setError(null);
    try {
      const paymentMethodStr = method === 'upi' ? 'UPI (GPay / PhonePe)' : method === 'card' ? 'Visa / Mastercard' : 'Net Banking';
      const result = await api.checkoutPayment({
        reservation_id: reservationId,
        amount: amount,
        payment_method: paymentMethodStr,
        simulate_failure: simulateFailure
      });
      setLoading(false);
      onSuccess(result);
      onClose();
    } catch (err: any) {
      setLoading(false);
      setError(err.message || 'Payment simulation failed');
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-navy-950/60 backdrop-blur-sm animate-in fade-in">
      <div className="bg-white rounded-2xl max-w-md w-full shadow-2xl border border-slate-100 overflow-hidden">
        
        {/* Modal Header */}
        <div className="p-5 border-b border-slate-100 bg-slate-50 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center font-bold">
              ₹
            </div>
            <div>
              <h3 className="font-bold text-sm text-navy-900">Checkout & Payment</h3>
              <p className="text-[11px] text-slate-500">Secure Mobility Payment Gateway</p>
            </div>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg text-slate-400 hover:text-navy-900 hover:bg-slate-200/50">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Fare Breakdown */}
        <div className="p-5 space-y-4">
          <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-3.5 space-y-2 text-xs">
            <div className="flex justify-between text-slate-600">
              <span>Facility</span>
              <span className="font-semibold text-navy-900">{facilityName}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Estimated Parking</span>
              <span className="font-semibold text-navy-900">{durationHours} Hours</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Base Rate + Tech Platform Fee</span>
              <span className="font-semibold text-navy-900">₹{amount.toFixed(2)}</span>
            </div>
            <div className="border-t border-slate-200 pt-2 flex justify-between items-center text-sm font-extrabold text-navy-900">
              <span>Total Payable</span>
              <span className="text-brand-600 text-base">₹{amount.toFixed(2)}</span>
            </div>
          </div>

          {/* Payment Method Tabs */}
          <div>
            <label className="block text-xs font-bold text-slate-700 mb-2">Select Payment Method</label>
            <div className="grid grid-cols-3 gap-2">
              <button
                type="button"
                onClick={() => setMethod('upi')}
                className={`p-2.5 rounded-xl border text-center transition-all ${
                  method === 'upi' ? 'border-brand-600 bg-brand-50 text-brand-700 font-bold' : 'border-slate-200 text-slate-600'
                }`}
              >
                <Smartphone className="w-4 h-4 mx-auto mb-1" />
                <span className="text-[11px] block">UPI Apps</span>
              </button>

              <button
                type="button"
                onClick={() => setMethod('card')}
                className={`p-2.5 rounded-xl border text-center transition-all ${
                  method === 'card' ? 'border-brand-600 bg-brand-50 text-brand-700 font-bold' : 'border-slate-200 text-slate-600'
                }`}
              >
                <CreditCard className="w-4 h-4 mx-auto mb-1" />
                <span className="text-[11px] block">Debit / Credit</span>
              </button>

              <button
                type="button"
                onClick={() => setMethod('netbanking')}
                className={`p-2.5 rounded-xl border text-center transition-all ${
                  method === 'netbanking' ? 'border-brand-600 bg-brand-50 text-brand-700 font-bold' : 'border-slate-200 text-slate-600'
                }`}
              >
                <ShieldCheck className="w-4 h-4 mx-auto mb-1" />
                <span className="text-[11px] block">NetBanking</span>
              </button>
            </div>
          </div>

          {/* Sandbox Notice Banner */}
          <div className="p-2.5 rounded-lg bg-blue-50 border border-blue-100 flex items-start space-x-2 text-[11px] text-blue-800">
            <Sparkles className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
            <p>
              <strong>Simulated Payment Environment:</strong> No real money will be charged. Razorpay / Stripe gateway architecture simulation with live transaction logging.
            </p>
          </div>

          {error && (
            <div className="p-2.5 rounded-lg bg-red-50 border border-red-100 flex items-center space-x-2 text-xs text-red-700">
              <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Action Buttons */}
          <div className="space-y-2 pt-2">
            <button
              onClick={() => handlePay(false)}
              disabled={loading}
              className="w-full py-3 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white font-bold text-sm shadow-md shadow-emerald-500/20 transition-all flex items-center justify-center space-x-2 disabled:opacity-50"
            >
              <CheckCircle2 className="w-4 h-4" />
              <span>{loading ? 'Processing Transaction...' : `Simulate Payment (₹${amount.toFixed(2)})`}</span>
            </button>

            <button
              onClick={() => handlePay(true)}
              disabled={loading}
              className="w-full py-2 rounded-xl bg-slate-100 hover:bg-red-50 text-slate-600 hover:text-red-700 text-xs font-semibold border border-slate-200 transition-colors"
            >
              Test Payment Failure Case (Card Declined Simulation)
            </button>
          </div>

        </div>

      </div>
    </div>
  );
};
