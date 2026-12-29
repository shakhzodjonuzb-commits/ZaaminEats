import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Shield, Users, Settings2, FileText, Sun, Moon } from "lucide-react";
import { BrandLogo } from "../../components/BrandLogo";
import { useApp } from "../../context/AppContext";
import { apiRequest } from "../../lib/api";
import { formatUZS } from "../../lib/format";
import type { UserProfile } from "../../lib/types";

interface Overview {
  environment: string;
  total_orders: number;
  active_orders: number;
  online_couriers: number;
  active_restaurants: number;
  pending_role_requests: number;
  demo_order_value_uzs: number;
  payment_status: string;
}

interface PricingForm {
  food_service_rate: string;
  starting_delivery_fee: number;
  per_km_rate: number;
  min_delivery_fee: number;
  max_service_distance_km: string;
  courier_service_rate: string;
  courier_fee_beneficiary: string;
}

export const AdminApp: React.FC = () => {
  const { user, setAuthOpen, dark, toggleDark, notify } = useApp();
  const [overview, setOverview] = useState<Overview | null>(null);
  const [users, setUsers] = useState<UserProfile[]>([]);
  const [pricing, setPricing] = useState<PricingForm | null>(null);
  const [audit, setAudit] = useState<Array<{ id: string; actor_role: string; action: string; target_type: string; reason: string; created_at: string }>>([]);

  const loadAll = async () => {
    if (!user) return;
    try {
      const [ov, us, pr, au] = await Promise.all([
        apiRequest<Overview>("/admin/overview"),
        apiRequest<{ items: UserProfile[] }>("/admin/users"),
        apiRequest<PricingForm>("/admin/pricing"),
        apiRequest<{ items: typeof audit }>("/admin/audit"),
      ]);
      setOverview(ov);
      setUsers(us.items);
      setPricing(pr);
      setAudit(au.items);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Admin ma'lumotlari yuklanmadi (Admin roli kerak).", "error");
    }
  };

  useEffect(() => {
    loadAll();
  }, [user]);

  const approveRole = async (userId: string, role: string) => {
    try {
      await apiRequest(`/admin/users/${userId}/approve-role`, {
        method: "POST",
        body: JSON.stringify({ role, reason: "Admin panel orqali tasdiqlandi" }),
      });
      notify(`Rol ${role} ga o'zgartirildi.`, "success");
      loadAll();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Xatolik.", "error");
    }
  };

  const savePricing = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pricing) return;
    try {
      const updated = await apiRequest<PricingForm>("/admin/pricing", {
        method: "PATCH",
        body: JSON.stringify(pricing),
      });
      setPricing(updated);
      notify("Tarif sozlamalari saqlandi.", "success");
      loadAll();
    } catch (err) {
      notify(err instanceof Error ? err.message : "Tarif saqlanmadi.", "error");
    }
  };

  return (
    <div className="min-h-screen bg-[#F6F9FF] dark:bg-[#07111F] pb-16">
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-[#0B1728]/90 backdrop-blur-md border-b border-slate-200/70 dark:border-white/10">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/" className="p-2 rounded-xl hover:bg-brand-50 dark:hover:bg-white/10"><ArrowLeft className="w-5 h-5" /></Link>
            <BrandLogo subtitle="Admin Panel · DEMO" />
          </div>
          <div className="flex items-center gap-2">
            <button onClick={toggleDark} className="p-2.5 rounded-xl bg-brand-50 dark:bg-white/5">
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            {!user && (
              <button onClick={() => setAuthOpen(true)} className="px-3.5 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold">
                Admin kirish
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 pt-6 space-y-6">
        {!user ? (
          <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-10 text-center border border-slate-200/70 dark:border-white/10">
            <Shield className="w-10 h-10 text-brand-600 mx-auto mb-3" />
            <p className="text-sm mb-4">Admin paneliga kirish uchun SUPER_ADMIN yoki boshqa admin hisobingizdan foydalaning.</p>
            <button onClick={() => setAuthOpen(true)} className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold">
              Kirish
            </button>
          </div>
        ) : (
          <>
            {overview && (
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                  <div className="text-xs text-slate-500">Jami buyurtmalar</div>
                  <div className="text-3xl font-extrabold mt-1">{overview.total_orders}</div>
                </div>
                <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                  <div className="text-xs text-slate-500">Faol restoranlar</div>
                  <div className="text-3xl font-extrabold mt-1">{overview.active_restaurants}</div>
                </div>
                <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                  <div className="text-xs text-slate-500">Onlayn kuryerlar</div>
                  <div className="text-3xl font-extrabold text-emerald-600 mt-1">{overview.online_couriers}</div>
                </div>
                <div className="p-5 rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 shadow-soft">
                  <div className="text-xs text-slate-500">Demo aylanma</div>
                  <div className="text-xl font-extrabold text-brand-600 mt-2">{formatUZS(overview.demo_order_value_uzs)}</div>
                </div>
              </div>
            )}

            {/* User Role Approval */}
            <section className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 p-5 shadow-soft">
              <h2 className="text-base font-bold flex items-center gap-2 mb-4">
                <Users className="w-4 h-4 text-brand-600" /> Foydalanuvchilar va rol tasdig'i
              </h2>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="text-slate-400 border-b border-slate-100 dark:border-white/10">
                    <tr>
                      <th className="py-2 pr-4">Foydalanuvchi</th>
                      <th className="py-2 pr-4">Joriy rol</th>
                      <th className="py-2 pr-4">So'rov</th>
                      <th className="py-2">Tasdiqlash</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-white/5">
                    {users.map((u) => (
                      <tr key={u.id}>
                        <td className="py-3 pr-4">
                          <div className="font-semibold">{u.full_name}</div>
                          <div className="text-slate-400">{u.email}</div>
                        </td>
                        <td className="py-3 pr-4 font-bold text-brand-600">{u.role}</td>
                        <td className="py-3 pr-4">{u.pending_role_request || "—"}</td>
                        <td className="py-3 flex flex-wrap gap-1.5">
                          <button onClick={() => approveRole(u.id, "RESTAURANT")} className="px-2.5 py-1 rounded-lg bg-brand-50 dark:bg-white/10 hover:bg-brand-100 font-semibold">
                            Restoran
                          </button>
                          <button onClick={() => approveRole(u.id, "COURIER")} className="px-2.5 py-1 rounded-lg bg-brand-50 dark:bg-white/10 hover:bg-brand-100 font-semibold">
                            Kuryer
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* Pricing Config */}
            {pricing && (
              <section className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 p-5 shadow-soft">
                <h2 className="text-base font-bold flex items-center gap-2 mb-4">
                  <Settings2 className="w-4 h-4 text-brand-600" /> Tarif sozlamalari (Admin)
                </h2>
                <form onSubmit={savePricing} className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
                  <label>
                    <span className="text-slate-500 block mb-1">Boshlang'ich yetkazish (S, so'm)</span>
                    <input
                      type="number"
                      value={pricing.starting_delivery_fee}
                      onChange={(e) => setPricing({ ...pricing, starting_delivery_fee: Number(e.target.value) })}
                      className="w-full px-3 py-2.5 rounded-xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10"
                    />
                  </label>
                  <label>
                    <span className="text-slate-500 block mb-1">Har km narxi (U, so'm)</span>
                    <input
                      type="number"
                      value={pricing.per_km_rate}
                      onChange={(e) => setPricing({ ...pricing, per_km_rate: Number(e.target.value) })}
                      className="w-full px-3 py-2.5 rounded-xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10"
                    />
                  </label>
                  <label>
                    <span className="text-slate-500 block mb-1">Kuryer xizmat ulushi oluvchi</span>
                    <select
                      value={pricing.courier_fee_beneficiary}
                      onChange={(e) => setPricing({ ...pricing, courier_fee_beneficiary: e.target.value })}
                      className="w-full px-3 py-2.5 rounded-xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10"
                    >
                      <option value="PLATFORM">PLATFORM</option>
                      <option value="COURIER">COURIER</option>
                    </select>
                  </label>
                  <div className="sm:col-span-3">
                    <button type="submit" className="px-5 py-2.5 rounded-xl bg-brand-600 text-white font-semibold hover:bg-brand-700">
                      Tarifni saqlash
                    </button>
                  </div>
                </form>
              </section>
            )}

            {/* Audit Log */}
            <section className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 p-5 shadow-soft">
              <h2 className="text-base font-bold flex items-center gap-2 mb-3">
                <FileText className="w-4 h-4 text-brand-600" /> Audit jurnali
              </h2>
              <div className="space-y-2 text-xs">
                {audit.length === 0 ? (
                  <p className="text-slate-500">Hozircha audit yozuvlari yo'q.</p>
                ) : (
                  audit.slice(0, 15).map((a) => (
                    <div key={a.id} className="flex justify-between gap-2 p-2.5 rounded-xl bg-brand-50/50 dark:bg-white/5">
                      <span><strong>{a.action}</strong> ({a.actor_role}) — {a.reason}</span>
                      <span className="text-slate-400 shrink-0">{a.target_type}</span>
                    </div>
                  ))
                )}
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  );
};
