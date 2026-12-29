import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Search,
  MapPin,
  Sun,
  Moon,
  Star,
  Clock,
  ShoppingBag,
  Plus,
  Minus,
  X,
  Home,
  Receipt,
  User as UserIcon,
  ShieldAlert,
  ArrowLeft,
  Store,
  Bike,
  Shield,
  RefreshCw,
} from "lucide-react";
import { BrandLogo } from "../../components/BrandLogo";
import { FoodImage } from "../../components/FoodImage";
import { OrderTimeline } from "../../components/OrderTimeline";
import { useApp } from "../../context/AppContext";
import { apiRequest } from "../../lib/api";
import { formatUZS } from "../../lib/format";
import type { Order, PriceSnapshot, Restaurant } from "../../lib/types";

const CUISINES = [
  "Hammasi",
  "Milliy taomlar",
  "Shashlik va gril",
  "Burger va fast-food",
  "Pitsa va italyan",
  "Kofe va shirinlik",
  "Doner va lavash",
  "Salat va sog'lom ovqat",
];

type Tab = "home" | "search" | "orders" | "profile";

export const CustomerApp: React.FC = () => {
  const {
    dark,
    toggleDark,
    user,
    setAuthOpen,
    logout,
    basket,
    basketRestaurant,
    addToBasket,
    updateQty,
    basketCount,
    basketSubtotal,
    orders,
    refreshOrders,
    placeOrderLocalOrRemote,
    notify,
  } = useApp();

  const [tab, setTab] = useState<Tab>("home");
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [selectedRest, setSelectedRest] = useState<Restaurant | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [cuisine, setCuisine] = useState("Hammasi");

  const [basketOpen, setBasketOpen] = useState(false);
  const [address, setAddress] = useState("Zomin sh., Mustaqillik ko'chasi, 12-uy");
  const [notes, setNotes] = useState("");
  const [quote, setQuote] = useState<PriceSnapshot | null>(null);
  const [placing, setPlacing] = useState(false);
  const [activeOrder, setActiveOrder] = useState<Order | null>(null);

  const loadRestaurants = async () => {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (query.trim()) params.set("q", query.trim());
      if (cuisine !== "Hammasi") params.set("cuisine", cuisine);
      const data = await apiRequest<{ items: Restaurant[] }>(`/restaurants?${params.toString()}`);
      setRestaurants(data.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Restoranlarni yuklab bo'lmadi.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRestaurants();
  }, [cuisine]);

  // Live poll orders when on orders tab or tracking an active order
  useEffect(() => {
    if (!user) return;
    refreshOrders();
    const timer = setInterval(refreshOrders, 4000);
    return () => clearInterval(timer);
  }, [user, tab]);

  useEffect(() => {
    if (activeOrder) {
      const latest = orders.find((o) => o.id === activeOrder.id);
      if (latest && latest.version !== activeOrder.version) {
        setActiveOrder(latest);
      }
    }
  }, [orders, activeOrder]);

  // Request live server price quote when basket bottom sheet opens
  useEffect(() => {
    if (!basketOpen || !basketRestaurant || basket.length === 0) return;
    apiRequest<PriceSnapshot>("/pricing/quote", {
      method: "POST",
      body: JSON.stringify({
        restaurant_id: basketRestaurant.id,
        items: basket.map((b) => ({ menu_item_id: b.menu_item_id, quantity: b.quantity })),
        delivery_lat: 39.9615,
        delivery_lng: 68.3970,
        vehicle_type: "MOTORCYCLE",
      }),
    })
      .then(setQuote)
      .catch(() => setQuote(null));
  }, [basketOpen, basket, basketRestaurant]);

  const openRestaurant = async (rest: Restaurant) => {
    setLoading(true);
    try {
      const full = await apiRequest<Restaurant>(`/restaurants/${rest.slug}`);
      setSelectedRest(full);
    } catch {
      notify("Menyu yuklanmadi.", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleCheckout = async (e: React.FormEvent) => {
    e.preventDefault();
    setPlacing(true);
    try {
      const order = await placeOrderLocalOrRemote(address, notes);
      setBasketOpen(false);
      setSelectedRest(null);
      setActiveOrder(order);
      setTab("orders");
    } catch (err) {
      notify(err instanceof Error ? err.message : "Buyurtma berishda xatolik.", "error");
    } finally {
      setPlacing(false);
    }
  };

  const handleRequestRole = async (requested_role: "RESTAURANT" | "COURIER") => {
    try {
      await apiRequest("/auth/request-role", {
        method: "POST",
        body: JSON.stringify({ requested_role }),
      });
      notify(`${requested_role === "RESTAURANT" ? "Restoran" : "Kuryer"} roli so'rovi yuborildi.`, "success");
    } catch (err) {
      notify(err instanceof Error ? err.message : "So'rov yuborilmadi.", "error");
    }
  };

  return (
    <div className="min-h-screen pb-28 bg-[#F6F9FF] dark:bg-[#07111F]">
      {/* Sticky Top Header */}
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-[#0B1728]/90 backdrop-blur-md border-b border-slate-200/70 dark:border-white/10">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between gap-3">
          {selectedRest ? (
            <button
              onClick={() => setSelectedRest(null)}
              className="inline-flex items-center gap-2 text-sm font-semibold text-brand-900 dark:text-white"
            >
              <ArrowLeft className="w-5 h-5" /> Orqaga
            </button>
          ) : (
            <BrandLogo subtitle="Zomin · Demo" />
          )}

          <div className="hidden md:flex items-center gap-1.5 text-xs font-medium text-slate-600 dark:text-slate-300 bg-brand-50 dark:bg-white/5 px-3 py-1.5 rounded-full">
            <MapPin className="w-3.5 h-3.5 text-brand-600" />
            Zomin sh., Jizzax vil.
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleDark}
              aria-label="Mavzuni almashtirish"
              className="p-2.5 rounded-xl bg-brand-50 dark:bg-white/5 text-brand-900 dark:text-white hover:bg-brand-100 transition"
            >
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            {user ? (
              <button
                onClick={() => setTab("profile")}
                className="px-3.5 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold hover:bg-brand-700 transition"
              >
                {user.full_name.split(" ")[0]}
              </button>
            ) : (
              <button
                onClick={() => setAuthOpen(true)}
                className="px-3.5 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold hover:bg-brand-700 transition"
              >
                Kirish
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 pt-4">
        {/* Restaurant Menu Detail View */}
        {selectedRest ? (
          <div className="animate-fade-in">
            <div className="relative h-56 sm:h-72 rounded-3xl overflow-hidden mb-5 shadow-soft">
              <FoodImage src={selectedRest.cover_url} alt={selectedRest.name} className="w-full h-full" />
              <div className="absolute inset-0 bg-gradient-to-t from-[#0B1F3A]/85 via-[#0B1F3A]/20 to-transparent" />
              <div className="absolute bottom-5 left-5 right-5 text-white">
                <div className="flex flex-wrap items-center gap-2 mb-1.5">
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-brand-600">
                    {selectedRest.cuisine}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold bg-white/20 backdrop-blur px-2.5 py-0.5 rounded-full">
                    <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-400" /> {selectedRest.rating} ({selectedRest.review_count})
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold bg-white/20 backdrop-blur px-2.5 py-0.5 rounded-full">
                    <Clock className="w-3.5 h-3.5" /> {selectedRest.delivery_eta}
                  </span>
                </div>
                <h1 className="text-2xl sm:text-3xl font-extrabold">{selectedRest.name}</h1>
                <p className="text-xs sm:text-sm text-white/85 mt-1">{selectedRest.description}</p>
              </div>
            </div>

            {(selectedRest.categories || []).map((cat) => (
              <section key={cat.id} className="mb-8">
                <h2 className="text-lg font-bold text-brand-900 dark:text-white mb-3">{cat.name}</h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {cat.items.map((item) => {
                    const inCart = basket.find((b) => b.menu_item_id === item.id);
                    return (
                      <div
                        key={item.id}
                        className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 overflow-hidden shadow-soft flex flex-col"
                      >
                        <FoodImage src={item.image_url} alt={item.name} className="w-full h-44" />
                        <div className="p-4 flex-1 flex flex-col justify-between gap-3">
                          <div>
                            <h3 className="font-bold text-brand-900 dark:text-white text-sm">{item.name}</h3>
                            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                              {item.description}
                            </p>
                          </div>
                          <div className="flex items-center justify-between gap-2 pt-1">
                            <span className="font-extrabold text-brand-600 dark:text-brand-400 text-sm">
                              {formatUZS(item.price_uzs)}
                            </span>
                            {inCart ? (
                              <div className="flex items-center gap-2 bg-brand-50 dark:bg-white/10 rounded-xl p-1">
                                <button
                                  onClick={() => updateQty(item.id, -1)}
                                  className="w-7 h-7 rounded-lg bg-white dark:bg-[#0B1728] flex items-center justify-center shadow-sm"
                                >
                                  <Minus className="w-3.5 h-3.5" />
                                </button>
                                <span className="text-xs font-bold w-5 text-center">{inCart.quantity}</span>
                                <button
                                  onClick={() => updateQty(item.id, 1)}
                                  className="w-7 h-7 rounded-lg bg-brand-600 text-white flex items-center justify-center"
                                >
                                  <Plus className="w-3.5 h-3.5" />
                                </button>
                              </div>
                            ) : (
                              <button
                                onClick={() => addToBasket(selectedRest, item)}
                                disabled={!item.is_available}
                                className="inline-flex items-center gap-1 px-3.5 py-2 rounded-xl bg-brand-600 hover:bg-brand-700 disabled:bg-slate-300 text-white text-xs font-semibold transition"
                              >
                                <Plus className="w-3.5 h-3.5" /> Qo'shish
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </section>
            ))}
          </div>
        ) : tab === "home" || tab === "search" ? (
          <div className="animate-fade-in">
            {/* Hero Banner */}
            {tab === "home" && (
              <div className="rounded-3xl bg-gradient-to-br from-brand-600 via-[#124BC2] to-brand-900 p-6 sm:p-8 text-white mb-6 shadow-float">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/15 text-[11px] font-semibold mb-3">
                  <ShieldAlert className="w-3.5 h-3.5" /> Demo rejim: to'lov olinmaydi
                </span>
                <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight leading-tight max-w-xl">
                  Zominning eng mazali taomlari — eshigingizgacha
                </h1>
                <p className="text-sm text-white/80 mt-2 max-w-lg">
                  8 ta demo restoran, 85+ taom. Buyurtma bering va restoran tayyorlashidan kuryer yetkazishigacha jonli kuzating.
                </p>
              </div>
            )}

            {/* Search */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                loadRestaurants();
              }}
              className="relative mb-4"
            >
              <Search className="w-4 h-4 text-slate-400 absolute left-4 top-3.5" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Restoran yoki taom qidiring (osh, burger, pitsa...)"
                className="w-full pl-11 pr-24 py-3 rounded-2xl bg-white dark:bg-[#0E1D33] border border-slate-200/80 dark:border-white/10 text-sm shadow-soft outline-none focus:ring-2 focus:ring-brand-600"
              />
              <button
                type="submit"
                className="absolute right-2 top-1.5 px-4 py-1.5 rounded-xl bg-brand-600 text-white text-xs font-semibold hover:bg-brand-700"
              >
                Qidirish
              </button>
            </form>

            {/* Category Chips */}
            <div className="flex gap-2 overflow-x-auto no-scrollbar pb-2 mb-5">
              {CUISINES.map((c) => (
                <button
                  key={c}
                  onClick={() => setCuisine(c)}
                  className={`shrink-0 px-4 py-2 rounded-full text-xs font-semibold border transition ${
                    cuisine === c
                      ? "bg-brand-600 text-white border-brand-600 shadow-sm"
                      : "bg-white dark:bg-[#0E1D33] text-slate-700 dark:text-slate-200 border-slate-200/80 dark:border-white/10 hover:border-brand-500"
                  }`}
                >
                  {c}
                </button>
              ))}
            </div>

            {/* States: Loading / Error / Empty / List */}
            {loading ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="rounded-3xl bg-white dark:bg-[#0E1D33] overflow-hidden border border-slate-200/60 dark:border-white/10 animate-pulse">
                    <div className="h-44 bg-slate-200 dark:bg-white/10" />
                    <div className="p-4 space-y-2.5">
                      <div className="h-4 w-2/3 bg-slate-200 dark:bg-white/10 rounded" />
                      <div className="h-3 w-full bg-slate-100 dark:bg-white/5 rounded" />
                      <div className="h-3 w-1/3 bg-slate-100 dark:bg-white/5 rounded" />
                    </div>
                  </div>
                ))}
              </div>
            ) : error ? (
              <div className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-red-200 dark:border-red-500/20 p-8 text-center">
                <p className="text-sm font-semibold text-red-600 dark:text-red-300 mb-3">{error}</p>
                <button
                  onClick={loadRestaurants}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-semibold"
                >
                  <RefreshCw className="w-3.5 h-3.5" /> Qayta urinish
                </button>
              </div>
            ) : restaurants.length === 0 ? (
              <div className="rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 p-10 text-center">
                <p className="text-sm font-semibold text-slate-600 dark:text-slate-300">
                  Mos restoran topilmadi. Filterni o'zgartirib ko'ring.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
                {restaurants.map((r) => (
                  <button
                    key={r.id}
                    onClick={() => openRestaurant(r)}
                    className="text-left group rounded-3xl bg-white dark:bg-[#0E1D33] border border-slate-200/70 dark:border-white/10 overflow-hidden shadow-soft hover:shadow-lg hover:-translate-y-0.5 transition-all"
                  >
                    <div className="relative h-48 overflow-hidden">
                      <FoodImage
                        src={r.cover_url}
                        alt={r.name}
                        className="w-full h-full group-hover:scale-105 transition-transform duration-300"
                      />
                      <div className="absolute top-3 left-3 flex gap-1.5">
                        <span className="px-2.5 py-1 rounded-full text-[11px] font-semibold bg-white/95 text-brand-900 shadow-sm">
                          {r.delivery_eta}
                        </span>
                      </div>
                      <div className="absolute top-3 right-3 px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#0B1F3A]/85 text-white flex items-center gap-1">
                        <Star className="w-3 h-3 fill-amber-400 text-amber-400" /> {r.rating}
                      </div>
                    </div>
                    <div className="p-4">
                      <div className="flex items-center justify-between gap-2">
                        <h3 className="font-bold text-brand-900 dark:text-white text-base truncate">{r.name}</h3>
                        <span className="text-xs font-medium text-slate-400">{r.price_tier}</span>
                      </div>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">{r.description}</p>
                      <div className="flex items-center justify-between mt-3 pt-3 border-t border-slate-100 dark:border-white/10 text-xs">
                        <span className="font-semibold text-brand-600 dark:text-brand-400">{r.cuisine}</span>
                        <span className="text-slate-500 dark:text-slate-400">Min: {formatUZS(r.min_order_uzs)}</span>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        ) : tab === "orders" ? (
          <div className="space-y-4 animate-fade-in">
            <h1 className="text-2xl font-extrabold text-brand-900 dark:text-white">Buyurtmalarim</h1>
            {!user ? (
              <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-8 text-center border border-slate-200/70 dark:border-white/10">
                <p className="text-sm text-slate-600 dark:text-slate-300 mb-4">
                  Buyurtmalaringizni jonli kuzatish uchun hisobingizga kiring.
                </p>
                <button
                  onClick={() => setAuthOpen(true)}
                  className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold"
                >
                  Kirish / Ro'yxatdan o'tish
                </button>
              </div>
            ) : orders.length === 0 ? (
              <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-8 text-center border border-slate-200/70 dark:border-white/10">
                <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">Hozircha buyurtmalaringiz yo'q.</p>
                <button
                  onClick={() => setTab("home")}
                  className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold"
                >
                  Restoranlarni ko'rish
                </button>
              </div>
            ) : (
              orders.map((o) => <OrderTimeline key={o.id} order={o} />)
            )}
          </div>
        ) : (
          <div className="space-y-4 animate-fade-in max-w-xl mx-auto">
            <h1 className="text-2xl font-extrabold text-brand-900 dark:text-white">Profil</h1>
            <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-5 border border-slate-200/70 dark:border-white/10 shadow-soft">
              {user ? (
                <div className="space-y-4">
                  <div>
                    <div className="text-lg font-bold text-brand-900 dark:text-white">{user.full_name}</div>
                    <div className="text-xs text-slate-500 dark:text-slate-400">{user.email}</div>
                    <span className="inline-block mt-2 px-3 py-1 rounded-full text-xs font-bold bg-brand-50 dark:bg-brand-600/20 text-brand-600 dark:text-brand-300">
                      Rol: {user.role}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-2.5 pt-2 border-t border-slate-100 dark:border-white/10">
                    <button
                      onClick={() => handleRequestRole("RESTAURANT")}
                      className="px-3 py-2.5 rounded-xl bg-brand-50 dark:bg-white/5 text-xs font-semibold text-brand-900 dark:text-white hover:bg-brand-100"
                    >
                      Restoran roli so'rash
                    </button>
                    <button
                      onClick={() => handleRequestRole("COURIER")}
                      className="px-3 py-2.5 rounded-xl bg-brand-50 dark:bg-white/5 text-xs font-semibold text-brand-900 dark:text-white hover:bg-brand-100"
                    >
                      Kuryer roli so'rash
                    </button>
                  </div>
                  <button
                    onClick={logout}
                    className="w-full py-2.5 rounded-xl border border-red-200 text-red-600 text-xs font-semibold hover:bg-red-50 dark:hover:bg-red-500/10"
                  >
                    Hisobdan chiqish
                  </button>
                </div>
              ) : (
                <div className="text-center py-3">
                  <p className="text-sm text-slate-600 dark:text-slate-300 mb-3">Tizimga kirmagansiz</p>
                  <button
                    onClick={() => setAuthOpen(true)}
                    className="px-5 py-2.5 rounded-2xl bg-brand-600 text-white text-sm font-semibold"
                  >
                    Kirish / Ro'yxatdan o'tish
                  </button>
                </div>
              )}
            </div>

            <div className="rounded-3xl bg-white dark:bg-[#0E1D33] p-5 border border-slate-200/70 dark:border-white/10 shadow-soft space-y-2.5">
              <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
                Platforma bo'limlari
              </div>
              <Link to="/restaurant" className="flex items-center gap-3 p-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 hover:bg-brand-100 text-sm font-semibold">
                <Store className="w-4 h-4 text-brand-600" /> Restoran kabineti (/restaurant)
              </Link>
              <Link to="/courier" className="flex items-center gap-3 p-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 hover:bg-brand-100 text-sm font-semibold">
                <Bike className="w-4 h-4 text-brand-600" /> Kuryer ilovasi (/courier)
              </Link>
              <Link to="/admin" className="flex items-center gap-3 p-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 hover:bg-brand-100 text-sm font-semibold">
                <Shield className="w-4 h-4 text-brand-600" /> Admin panel (/admin)
              </Link>
            </div>
          </div>
        )}
      </main>

      {/* Floating Basket Button */}
      {basketCount > 0 && (
        <div className="fixed bottom-20 left-4 right-4 z-30 max-w-md mx-auto animate-fade-in">
          <button
            onClick={() => setBasketOpen(true)}
            className="w-full flex items-center justify-between px-5 py-3.5 rounded-2xl bg-brand-600 hover:bg-brand-700 text-white shadow-float transition"
          >
            <span className="flex items-center gap-2.5 font-bold text-sm">
              <span className="w-6 h-6 rounded-lg bg-white/20 flex items-center justify-center text-xs">
                {basketCount}
              </span>
              Savatni ko'rish
            </span>
            <span className="font-extrabold text-sm">{formatUZS(basketSubtotal)}</span>
          </button>
        </div>
      )}

      {/* Mobile-first Bottom Navigation */}
      <nav className="fixed bottom-0 inset-x-0 z-30 bg-white/95 dark:bg-[#0B1728]/95 backdrop-blur-md border-t border-slate-200/70 dark:border-white/10">
        <div className="max-w-md mx-auto grid grid-cols-4 h-16">
          {[
            { id: "home", label: "Asosiy", icon: Home },
            { id: "search", label: "Qidiruv", icon: Search },
            { id: "orders", label: "Buyurtma", icon: Receipt },
            { id: "profile", label: "Profil", icon: UserIcon },
          ].map((item) => {
            const Icon = item.icon;
            const active = tab === item.id && !selectedRest;
            return (
              <button
                key={item.id}
                onClick={() => {
                  setSelectedRest(null);
                  setTab(item.id as Tab);
                }}
                className={`flex flex-col items-center justify-center gap-1 text-[11px] font-semibold transition ${
                  active ? "text-brand-600 dark:text-brand-400" : "text-slate-500 dark:text-slate-400"
                }`}
              >
                <Icon className="w-5 h-5" />
                {item.label}
              </button>
            );
          })}
        </div>
      </nav>

      {/* Bottom Sheet Checkout Modal */}
      {basketOpen && (
        <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-[#0B1F3A]/55 backdrop-blur-sm">
          <div className="w-full max-w-lg bg-white dark:bg-[#0D1A2D] rounded-t-3xl sm:rounded-3xl p-6 max-h-[90vh] overflow-y-auto animate-sheet-up">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-xl font-extrabold text-brand-900 dark:text-white flex items-center gap-2">
                  <ShoppingBag className="w-5 h-5 text-brand-600" /> Savat
                </h2>
                {basketRestaurant && (
                  <p className="text-xs text-slate-500 dark:text-slate-400">{basketRestaurant.name}</p>
                )}
              </div>
              <button onClick={() => setBasketOpen(false)} className="p-2 rounded-full hover:bg-slate-100 dark:hover:bg-white/10">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-3 mb-4">
              {basket.map((it) => (
                <div key={it.menu_item_id} className="flex items-center justify-between gap-3 p-3 rounded-2xl bg-brand-50/70 dark:bg-white/5">
                  <div className="min-w-0">
                    <div className="text-sm font-bold truncate">{it.name}</div>
                    <div className="text-xs text-slate-500">{formatUZS(it.price_uzs)}</div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <button onClick={() => updateQty(it.menu_item_id, -1)} className="w-7 h-7 rounded-lg bg-white dark:bg-white/10 flex items-center justify-center">
                      <Minus className="w-3.5 h-3.5" />
                    </button>
                    <span className="text-xs font-bold w-5 text-center">{it.quantity}</span>
                    <button onClick={() => updateQty(it.menu_item_id, 1)} className="w-7 h-7 rounded-lg bg-brand-600 text-white flex items-center justify-center">
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>

            <div className="p-3.5 rounded-2xl bg-amber-50 dark:bg-amber-500/15 border border-amber-200 dark:border-amber-400/20 text-amber-800 dark:text-amber-300 text-xs font-semibold flex items-center gap-2 mb-4">
              <ShieldAlert className="w-4 h-4 shrink-0" />
              Demo: to'lov olinmaydi. Karta yoki pul ma'lumotlari so'ralmaydi.
            </div>

            {quote && (
              <div className="space-y-1.5 text-xs mb-4 p-4 rounded-2xl border border-slate-200/70 dark:border-white/10">
                <div className="flex justify-between"><span>Taomlar</span><span>{formatUZS(quote.food_subtotal)}</span></div>
                <div className="flex justify-between"><span>Xizmat haqi (1%)</span><span>{formatUZS(quote.food_service_fee)}</span></div>
                <div className="flex justify-between">
                  <span>Yetkazib berish ({quote.distance_km} km, taxminiy)</span>
                  <span>{formatUZS(quote.vehicle_adjusted_delivery_fee)}</span>
                </div>
                <div className="flex justify-between"><span>Kuryer xizmat ulushi</span><span>{formatUZS(quote.courier_service_fee)}</span></div>
                <div className="flex justify-between pt-2 border-t border-slate-200/70 dark:border-white/10 text-sm font-extrabold text-brand-900 dark:text-white">
                  <span>Jami (Demo)</span>
                  <span>{formatUZS(quote.customer_total)}</span>
                </div>
              </div>
            )}

            <form onSubmit={handleCheckout} className="space-y-3">
              <input
                required
                value={address}
                onChange={(e) => setAddress(e.target.value)}
                placeholder="Yetkazib berish manzili"
                className="w-full px-4 py-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10 text-sm outline-none focus:ring-2 focus:ring-brand-600"
              />
              <input
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Kuryer uchun izoh (ixtiyoriy)"
                className="w-full px-4 py-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10 text-sm outline-none focus:ring-2 focus:ring-brand-600"
              />
              <button
                type="submit"
                disabled={placing}
                className="w-full py-3.5 rounded-2xl bg-brand-600 hover:bg-brand-700 text-white font-bold text-sm shadow-float transition"
              >
                {placing ? "Yuborilmoqda..." : "Buyurtma berish (Demo: to'lov olinmaydi)"}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
