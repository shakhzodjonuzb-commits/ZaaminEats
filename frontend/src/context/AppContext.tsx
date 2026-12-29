import React, { createContext, useContext, useEffect, useState } from "react";
import { apiRequest, getStoredToken, setStoredToken } from "../lib/api";
import type { BasketItem, Order, Restaurant, UserProfile } from "../lib/types";

interface Toast {
  id: number;
  message: string;
  tone: "info" | "success" | "error";
}

interface AppContextValue {
  dark: boolean;
  toggleDark: () => void;
  user: UserProfile | null;
  authOpen: boolean;
  setAuthOpen: (v: boolean) => void;
  login: (email: string, password: string) => Promise<void>;
  register: (fullName: string, email: string, password: string) => Promise<void>;
  loginWithGoogle: () => Promise<void>;
  logout: () => void;
  basketRestaurant: Restaurant | null;
  basket: BasketItem[];
  addToBasket: (rest: Restaurant, item: { id: string; name: string; price_uzs: number; image_url: string }) => void;
  updateQty: (menuItemId: string, delta: number) => void;
  clearBasket: () => void;
  basketCount: number;
  basketSubtotal: number;
  orders: Order[];
  refreshOrders: () => Promise<void>;
  placeOrderLocalOrRemote: (address: string, notes: string) => Promise<Order>;
  notify: (message: string, tone?: "info" | "success" | "error") => void;
}

const AppContext = createContext<AppContextValue | null>(null);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [dark, setDark] = useState<boolean>(() => localStorage.getItem("zaamineats_theme") === "dark");
  const [user, setUser] = useState<UserProfile | null>(null);
  const [authOpen, setAuthOpen] = useState(false);
  const [basketRestaurant, setBasketRestaurant] = useState<Restaurant | null>(null);
  const [basket, setBasket] = useState<BasketItem[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [toasts, setToasts] = useState<Toast[]>([]);

  useEffect(() => {
    const root = document.documentElement;
    if (dark) root.classList.add("dark");
    else root.classList.remove("dark");
    localStorage.setItem("zaamineats_theme", dark ? "dark" : "light");
  }, [dark]);

  // Handle Netlify Identity OAuth callback & restore session
  useEffect(() => {
    const init = async () => {
      try {
        const siteUrl = import.meta.env.VITE_NETLIFY_IDENTITY_SITE_URL;
        if (siteUrl) {
          const identity = await import("@netlify/identity");
          await identity.handleAuthCallback?.();
          const nfUser = (await identity.getUser?.()) as { jwt?: () => Promise<string> } | null | undefined;
          if (nfUser && typeof nfUser.jwt === "function") {
            const token = await nfUser.jwt();
            setStoredToken(token);
          }
        }
      } catch {
        // Netlify Identity not configured on this origin — continue gracefully
      }
      if (getStoredToken()) {
        try {
          const profile = await apiRequest<UserProfile>("/auth/me");
          setUser(profile);
        } catch {
          setStoredToken(null);
        }
      }
    };
    init();
  }, []);

  const notify = (message: string, tone: "info" | "success" | "error" = "info") => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, message, tone }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 3500);
  };

  const login = async (email: string, password: string) => {
    const data = await apiRequest<{ access_token: string; user: UserProfile }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setStoredToken(data.access_token);
    setUser(data.user);
    notify(`Xush kelibsiz, ${data.user.full_name}!`, "success");
    await refreshOrders();
  };

  const register = async (fullName: string, email: string, password: string) => {
    const data = await apiRequest<{ access_token: string; user: UserProfile }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ full_name: fullName, email, password }),
    });
    setStoredToken(data.access_token);
    setUser(data.user);
    notify("Hisobingiz yaratildi (Mijoz).", "success");
  };

  const loginWithGoogle = async () => {
    const siteUrl = import.meta.env.VITE_NETLIFY_IDENTITY_SITE_URL;
    if (!siteUrl) {
      throw new Error("Netlify Identity sozlanmagan (VITE_NETLIFY_IDENTITY_SITE_URL bo'sh). Email/parol bilan kiring.");
    }
    const identity = await import("@netlify/identity");
    if (identity.oauthLogin) {
      await identity.oauthLogin("google");
    } else {
      throw new Error("Google OAuth ushbu muhitda mavjud emas.");
    }
  };

  const logout = () => {
    setStoredToken(null);
    setUser(null);
    setOrders([]);
    notify("Hisobdan chiqdingiz.", "info");
  };

  const addToBasket = (
    rest: Restaurant,
    item: { id: string; name: string; price_uzs: number; image_url: string }
  ) => {
    if (basketRestaurant && basketRestaurant.id !== rest.id && basket.length > 0) {
      const ok = window.confirm(
        `Savatda "${basketRestaurant.name}" taomlari bor. Yangi savatni "${rest.name}" bilan boshlaysizmi?`
      );
      if (!ok) return;
      setBasket([{ menu_item_id: item.id, name: item.name, price_uzs: item.price_uzs, image_url: item.image_url, quantity: 1 }]);
      setBasketRestaurant(rest);
      notify(`${item.name} savatga qo'shildi`, "success");
      return;
    }
    setBasketRestaurant(rest);
    setBasket((prev) => {
      const found = prev.find((i) => i.menu_item_id === item.id);
      if (found) {
        return prev.map((i) => (i.menu_item_id === item.id ? { ...i, quantity: i.quantity + 1 } : i));
      }
      return [...prev, { menu_item_id: item.id, name: item.name, price_uzs: item.price_uzs, image_url: item.image_url, quantity: 1 }];
    });
    notify(`${item.name} savatga qo'shildi`, "success");
  };

  const updateQty = (menuItemId: string, delta: number) => {
    setBasket((prev) => {
      const next = prev
        .map((i) => (i.menu_item_id === menuItemId ? { ...i, quantity: i.quantity + delta } : i))
        .filter((i) => i.quantity > 0);
      if (next.length === 0) setBasketRestaurant(null);
      return next;
    });
  };

  const clearBasket = () => {
    setBasket([]);
    setBasketRestaurant(null);
  };

  const refreshOrders = async () => {
    if (!getStoredToken()) return;
    try {
      const res = await apiRequest<{ items: Order[] }>("/orders");
      setOrders(res.items);
    } catch {
      // ignore if offline
    }
  };

  const placeOrderLocalOrRemote = async (address: string, notes: string): Promise<Order> => {
    if (!basketRestaurant || basket.length === 0) {
      throw new Error("Savat bo'sh.");
    }
    if (!user) {
      setAuthOpen(true);
      throw new Error("Buyurtma berish uchun avval hisobga kiring.");
    }
    const created = await apiRequest<Order>("/orders", {
      method: "POST",
      body: JSON.stringify({
        restaurant_id: basketRestaurant.id,
        items: basket.map((b) => ({ menu_item_id: b.menu_item_id, quantity: b.quantity })),
        delivery_address: address,
        delivery_notes: notes,
        delivery_lat: 39.9615,
        delivery_lng: 68.3970,
        vehicle_type: "MOTORCYCLE",
        auto_demo: true,
      }),
    });
    setOrders((prev) => [created, ...prev]);
    clearBasket();
    notify("Demo: to'lov olinmaydi. Buyurtma restoranga yuborildi!", "success");
    return created;
  };

  const basketCount = basket.reduce((s, i) => s + i.quantity, 0);
  const basketSubtotal = basket.reduce((s, i) => s + i.price_uzs * i.quantity, 0);

  return (
    <AppContext.Provider
      value={{
        dark,
        toggleDark: () => setDark((d) => !d),
        user,
        authOpen,
        setAuthOpen,
        login,
        register,
        loginWithGoogle,
        logout,
        basketRestaurant,
        basket,
        addToBasket,
        updateQty,
        clearBasket,
        basketCount,
        basketSubtotal,
        orders,
        refreshOrders,
        placeOrderLocalOrRemote,
        notify,
      }}
    >
      {children}
      {/* Floating Toast Container */}
      <div className="fixed top-4 right-4 z-[60] flex flex-col gap-2 max-w-xs w-full pointer-events-none">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`pointer-events-auto animate-fade-in rounded-2xl px-4 py-3 text-xs font-semibold shadow-lg border ${
              t.tone === "success"
                ? "bg-emerald-600 text-white border-emerald-500"
                : t.tone === "error"
                ? "bg-red-600 text-white border-red-500"
                : "bg-brand-900 text-white border-white/10"
            }`}
          >
            {t.message}
          </div>
        ))}
      </div>
    </AppContext.Provider>
  );
};

export function useApp(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
