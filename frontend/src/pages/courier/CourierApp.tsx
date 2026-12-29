import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Bike, MapPin, Navigation, CheckCircle2, Sun, Moon, AlertTriangle } from "lucide-react";
import { BrandLogo } from "../../components/BrandLogo";
import { useApp } from "../../context/AppContext";
import { apiRequest } from "../../lib/api";
import { STATE_LABELS_UZ, formatUZS } from "../../lib/format";
import type { Order } from "../../lib/types";

export const CourierApp: React.FC = () => {
  const { user, setAuthOpen, dark, toggleDark, notify } = useApp();
  const [online, setOnline] = useState(true);
  const [orders, setOrders] = useState<Order[]>([]);

  const loadOrders = async () => {
    if (!user) return;
    try {
      const res = await apiRequest<{ items: Order[] }>("/orders");
      setOrders(res.items);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadOrders();
    const t = setInterval(loadOrders, 5000);
    return () => clearInterval(t);
  }, [user]);

  const act = async (order: Order, to_status: string, reason = "") => {
    try {
      await apiRequest(`/orders/${order.id}/transition`, {
        method: "POST",
        body: JSON.stringify({ to_status, reason, expected_version: order.version }),
      });
      notify(`Holat yangilandi: ${STATE_LABELS_UZ[to_status]}`, "success");
      loadOrders();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Amal bajarilmadi.", "error");
    }
  };

  const completed = orders.filter((o) => o.status === "DELIVERED");
  const estimatedEarnings = completed.reduce(
    (s, o) => s + (o.price_snapshot?.estimated_courier_payout || 0),
    0
  );

  return (
    <div className="min-h-screen bg-[#F6F9FF] dark:bg-[#07111F] pb-12">
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-[#0B1728]/90 backdrop-blur-md border-b border-slate-200/70 dark:border-white/10">
        <div className="max-w-4xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="p-2 rounded-xl hover:bg-brand-50 dark:hover:bg-white/10"><ArrowLeft className="w-5 h-5" /></Link>
            <BrandLogo subtitle="Kuryer Ilovasi" />
          </div>
          <div className="flex items-center gap-2">
            <button onClick={toggleDark} className="p-2.5 rounded-xl bg-brand-50 dark:bg-white/5">
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            {!user && (
              <button onClick={() => setAuthOpen(true)} className="px-3.5 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                Kirish
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 pt-6 space-y-5">
        <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft flex items-center justify-between gap-4">
          <div>
            <div className="text-sm font-bold flex items-center gap-2">
              <Bike className="w-4 h-4 text-brand-600" />
              {online ? "Liniyadasiz (Onlayn)" : "Oflayn"}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              PWA faqat ilova ochiq paytda joylashuvni yuboradi. Onlayn bo'lish buyurtmani kafolatlamaydi.
            </p>
          </div>
          <button
            onClick={() => setOnline((o) => !o)}
            className={`px-4 py-2 rounded-2xl text-xs font-bold transition shrink-0 ${
              online ? "bg-emerald-600 text-white" : "bg-slate-200 dark:bg-white/10 text-slate-700 dark:text-white"
            }`}
          >
            {online ? "Onlayn" : "Oflayn"}
          </button>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className="p-4 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10">
            <div className="text-xs text-slate-500">Yakunlangan</div>
            <div className="text-2xl font-extrabold mt-1">{completed.length}</div>
          </div>
          <div className="p-4 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10">
            <div className="text-xs text-slate-500">Taxminiy daromad (Demo)</div>
            <div className="text-xl font-extrabold text-brand-600 dark:text-brand-400 mt-1">{formatUZS(estimatedEarnings)}</div>
          </div>
        </div>

        {!user ? (
          <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-8 text-center border border-slate-200/70 dark:border-white/10">
            <button onClick={() => setAuthOpen(true)} className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold">
              Kuryer sifatida kirish
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {orders.map((o) => (
              <div key={o.id} className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                <div className="flex justify-between items-start gap-2 mb-3">
                  <div>
                    <span className="text-xs font-bold text-brand-600">{o.order_number}</span>
                    <div className="font-bold text-sm">{o.restaurant?.name}</div>
                    <div className="text-xs text-slate-500 flex items-center gap-1 mt-1">
                      <MapPin className="w-3.5 h-3.5" /> {o.delivery_address}
                    </div>
                  </div>
                  <span className="px-3 py-1 rounded-full text-[11px] font-semibold bg-brand-50 dark:bg-white/10">
                    {STATE_LABELS_UZ[o.status] || o.status}
                  </span>
                </div>
                <div className="flex flex-wrap gap-2">
                  {o.status === "READY_FOR_PICKUP" && (
                    <button onClick={() => act(o, "COURIER_ASSIGNED")} className="px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                      Yetkazishni qabul qilish
                    </button>
                  )}
                  {o.status === "COURIER_ASSIGNED" && (
                    <button onClick={() => act(o, "PICKED_UP")} className="px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                      Buyurtmani oldim
                    </button>
                  )}
                  {o.status === "PICKED_UP" && (
                    <button onClick={() => act(o, "ON_THE_WAY")} className="inline-flex items-center gap-1 px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                      <Navigation className="w-3.5 h-3.5" /> Yo'lga chiqdim
                    </button>
                  )}
                  {o.status === "ON_THE_WAY" && (
                    <>
                      <button onClick={() => act(o, "DELIVERED")} className="inline-flex items-center gap-1 px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold">
                        <CheckCircle2 className="w-3.5 h-3.5" /> Yetkazib berildi
                      </button>
                      <button
                        onClick={() => act(o, "DELIVERY_ISSUE", "Mijoz bilan bog'lanib bo'lmadi")}
                        className="inline-flex items-center gap-1 px-4 py-2 rounded-xl border border-amber-300 text-amber-700 text-xs font-semibold"
                      >
                        <AlertTriangle className="w-3.5 h-3.5" /> Muammo haqida xabar
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
};
