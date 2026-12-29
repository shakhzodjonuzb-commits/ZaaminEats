import React from "react";
import { Check, Clock, Bike, UtensilsCrossed, ShieldAlert } from "lucide-react";
import { ORDER_STEPS, STATE_LABELS_UZ, formatTimeShort } from "../lib/format";
import type { Order } from "../lib/types";

interface OrderTimelineProps {
  order: Order;
}

export const OrderTimeline: React.FC<OrderTimelineProps> = ({ order }) => {
  const currentIdx = ORDER_STEPS.findIndex((s) => s.key === order.status);
  const isTerminalIssue = ["REJECTED", "CANCELLED", "DELIVERY_ISSUE"].includes(order.status);

  return (
    <div className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 p-5 shadow-soft">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
        <div>
          <span className="text-xs font-semibold text-brand-600 dark:text-brand-400 uppercase tracking-wider">
            {order.order_number}
          </span>
          <h3 className="text-lg font-bold text-brand-900 dark:text-white">
            {STATE_LABELS_UZ[order.status] || order.status}
          </h3>
        </div>
        <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-amber-50 dark:bg-amber-500/15 text-amber-800 dark:text-amber-300 border border-amber-200/70 dark:border-amber-400/20">
          <ShieldAlert className="w-3.5 h-3.5" />
          Demo: to'lov olinmaydi
        </span>
      </div>

      {isTerminalIssue ? (
        <div className="p-4 rounded-2xl bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300 text-sm">
          Buyurtma holati: <strong>{STATE_LABELS_UZ[order.status] || order.status}</strong>.
          To'lov integratsiyasi o'chirilgani sababli pul yechilmagan va qaytarish talab qilinmaydi.
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-5">
          {ORDER_STEPS.map((step, idx) => {
            const done = currentIdx >= 0 && idx < currentIdx;
            const active = idx === currentIdx;
            return (
              <div
                key={step.key}
                className={`p-3 rounded-2xl border transition-all ${
                  active
                    ? "border-brand-600 bg-brand-50 dark:bg-brand-600/20 shadow-sm"
                    : done
                    ? "border-emerald-200 dark:border-emerald-500/30 bg-emerald-50/60 dark:bg-emerald-500/10"
                    : "border-slate-200/70 dark:border-white/10 opacity-60"
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <div
                    className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                      done
                        ? "bg-emerald-500 text-white"
                        : active
                        ? "bg-brand-600 text-white animate-pulse"
                        : "bg-slate-200 dark:bg-white/10 text-slate-600 dark:text-slate-300"
                    }`}
                  >
                    {done ? <Check className="w-3.5 h-3.5" /> : idx + 1}
                  </div>
                  {active && <Clock className="w-3.5 h-3.5 text-brand-600 dark:text-brand-400" />}
                </div>
                <div className="text-xs font-semibold text-brand-900 dark:text-white leading-snug">
                  {step.label}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {order.courier && (
        <div className="flex items-center justify-between p-3.5 rounded-2xl bg-brand-50/80 dark:bg-white/5 border border-brand-100 dark:border-white/10 mb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-brand-600 text-white flex items-center justify-center">
              <Bike className="w-5 h-5" />
            </div>
            <div>
              <div className="text-sm font-bold text-brand-900 dark:text-white">{order.courier.full_name}</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">
                Transport: {order.courier.vehicle_type} · Reyting: ★ {order.courier.rating}
              </div>
            </div>
          </div>
          <span className="text-xs font-semibold text-brand-600 dark:text-brand-400">Avto biriktirildi</span>
        </div>
      )}

      {order.history.length > 0 && (
        <div className="space-y-2 border-t border-slate-100 dark:border-white/10 pt-3">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
            <UtensilsCrossed className="w-3.5 h-3.5" /> Holatlar tarixi (jonli)
          </div>
          {order.history.map((h, i) => (
            <div key={i} className="flex items-start justify-between gap-3 text-xs">
              <div>
                <span className="font-semibold text-brand-900 dark:text-white">{h.label_uz}</span>
                {h.reason && <span className="text-slate-500 dark:text-slate-400"> — {h.reason}</span>}
              </div>
              <span className="text-slate-400 shrink-0">{formatTimeShort(h.created_at)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
