import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, CheckCircle2, ChefHat, Clock, PackageCheck, XCircle, Sun, Moon } from "lucide-react";
import { BrandLogo } from "../../components/BrandLogo";
import { useApp } from "../../context/AppContext";
import { apiRequest } from "../../lib/api";
import { STATE_LABELS_UZ, formatUZS } from "../../lib/format";
import type { Order } from "../../lib/types";

export const RestaurantApp: React.FC = () => {
  const { user, setAuthOpen, dark, toggleDark, notify } = useApp();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  const loadOrders = async () => {
    if (!user) return;
    setLoading(true);
    try {
      const res = await apiRequest<{ items: Order[] }>("/orders");
      setOrders(res.items);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Buyurtmalarni yuklab bo'lmadi.", "error");
    } finally {
      setLoading(false);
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

  const pendingCount = orders.filter((o) => o.status === "RESTAURANT_PENDING").length;
  const activeCount = orders.filter((o) => ["ACCEPTED", "PREPARING", "READY_FOR_PICKUP"].includes(o.status)).length;
  const demoTotal = orders.reduce((s, o) => s + o.food_subtotal_uzs, 0);

  return (
    <div className="min-h-screen bg-[#F6F9FF] dark:bg-[#07111F] pb-12">
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-[#0B1728]/90 backdrop-blur-md border-b border-slate-200/70 dark:border-white/10">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="p-2 rounded-xl hover:bg-brand-50 dark:hover:bg-white/10"><ArrowLeft className="w-5 h-5" /></Link>
            <BrandLogo subtitle="Restoran Hamkor Kabineti" />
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

      <main className="max-w-6xl mx-auto px-4 pt-6 space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
            <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5"><Clock className="w-4 h-4 text-amber-500" /> Yangi buyurtmalar</div>
            <div className="text-3xl font-extrabold mt-2">{pendingCount}</div>
          </div>
          <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
            <div className="text-xs font-semibold text-slate-500 flex items-center gap-1.5"><ChefHat className="w-4 h-4 text-brand-600" /> Jarayonda</div>
            <div className="text-3xl font-extrabold mt-2">{activeCount}</div>
          </div>
          <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
            <div className="text-xs font-semibold text-slate-500">Taxminiy buyurtma qiymati (Demo)</div>
            <div className="text-2xl font-extrabold text-brand-600 dark:text-brand-400 mt-2">{formatUZS(demoTotal)}</div>
          </div>
        </div>

        {!user ? (
          <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-10 text-center border border-slate-200/70 dark:border-white/10">
            <p className="text-sm mb-4">Buyurtmalarni boshqarish uchun restoran yoki admin hisobiga kiring.</p>
            <button onClick={() => setAuthOpen(true)} className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold">
              Hisobga kirish
            </button>
          </div>
        ) : loading && orders.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">Yuklanmoqda...</div>
        ) : orders.length === 0 ? (
          <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-10 text-center border border-slate-200/70 dark:border-white/10 text-sm text-slate-500">
            Hozircha kiruvchi buyurtmalar yo'q.
          </div>
        ) : (
          <div className="space-y-4">
            {orders.map((o) => (
              <div key={o.id} className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <div>
                    <span className="text-xs font-bold text-brand-600">{o.order_number}</span>
                    <h3 className="text-base font-bold">{o.restaurant?.name || "Restoran"}</h3>
                    <p className="text-xs text-slate-500">{o.delivery_address}</p>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs font-semibold bg-brand-50 dark:bg-white/10 text-brand-700 dark:text-brand-300">
                    {STATE_LABELS_UZ[o.status] || o.status}
                  </span>
                </div>
                <div className="space-y-1 text-xs mb-4 bg-brand-50/50 dark:bg-white/5 p-3 rounded-2xl">
                  {o.items.map((it) => (
                    <div key={it.id} className="flex justify-between">
                      <span>{it.quantity}× {it.name}</span>
                      <span className="font-semibold">{formatUZS(it.line_total_uzs)}</span>
                    </div>
                  ))}
                </div>
                <div className="flex flex-wrap gap-2">
                  {o.status === "RESTAURANT_PENDING" && (
                    <>
                      <button onClick={() => act(o, "ACCEPTED")} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                        <CheckCircle2 className="w-4 h-4" /> Qabul qilish
                      </button>
                      <button
                        onClick={() => act(o, "REJECTED", "Hozirda bandlik sababli rad etildi")}
                        className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-red-200 text-red-600 text-xs font-semibold"
                      >
                        <XCircle className="w-4 h-4" /> Rad etish
                      </button>
                    </>
                  )}
                  {o.status === "ACCEPTED" && (
                    <button onClick={() => act(o, "PREPARING")} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                      <ChefHat className="w-4 h-4" /> Tayyorlashni boshlash
                    </button>
                  )}
                  {o.status === "PREPARING" && (
                    <button onClick={() => act(o, "READY_FOR_PICKUP")} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold">
                      <PackageCheck className="w-4 h-4" /> Olib ketishga tayyor
                    </button>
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
