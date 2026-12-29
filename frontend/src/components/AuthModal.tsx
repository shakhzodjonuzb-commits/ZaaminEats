import React, { useState } from "react";
import { X, Mail, Lock, User, Chrome, ShieldCheck, AlertCircle } from "lucide-react";
import { useApp } from "../context/AppContext";

interface AuthModalProps {
  open: boolean;
  onClose: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ open, onClose }) => {
  const { login, register, loginWithGoogle } = useApp();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register(fullName, email, password);
      }
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Kirishda xatolik yuz berdi.");
    } finally {
      setLoading(false);
    }
  };

  const handleGoogle = async () => {
    setError("");
    setLoading(true);
    try {
      await loginWithGoogle();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Google orqali kirish hozircha sozlanmagan.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-[#0B1F3A]/50 backdrop-blur-sm p-0 sm:p-4">
      <div className="w-full max-w-md bg-white dark:bg-[#0D1A2D] rounded-t-3xl sm:rounded-3xl p-6 shadow-2xl border border-slate-200/70 dark:border-white/10 animate-sheet-up">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h2 className="text-xl font-bold text-brand-900 dark:text-white">
              {mode === "login" ? "Hisobga kirish" : "Ro'yxatdan o'tish"}
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Yangi foydalanuvchi avtomatik <strong>Mijoz</strong> rolini oladi.
            </p>
          </div>
          <button
            onClick={onClose}
            aria-label="Yopish"
            className="p-2 rounded-full hover:bg-slate-100 dark:hover:bg-white/10 text-slate-500"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <button
          type="button"
          onClick={handleGoogle}
          disabled={loading}
          className="w-full flex items-center justify-center gap-2.5 py-3 px-4 rounded-2xl border border-slate-200 dark:border-white/15 bg-white dark:bg-white/5 hover:bg-brand-50 dark:hover:bg-white/10 font-semibold text-sm text-brand-900 dark:text-white transition"
        >
          <Chrome className="w-4 h-4 text-brand-600" />
          Google bilan davom etish (Netlify Identity)
        </button>

        <div className="flex items-center gap-3 my-4 text-xs text-slate-400">
          <div className="h-px flex-1 bg-slate-200 dark:bg-white/10" />
          <span>yoki email bilan</span>
          <div className="h-px flex-1 bg-slate-200 dark:bg-white/10" />
        </div>

        {error && (
          <div className="mb-4 flex items-start gap-2 p-3 rounded-xl bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300 text-xs">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          {mode === "register" && (
            <label className="block">
              <span className="text-xs font-medium text-slate-600 dark:text-slate-300 mb-1 block">To'liq ism</span>
              <div className="relative">
                <User className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                <input
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Masalan: Dilnoza Karimova"
                  className="w-full pl-10 pr-4 py-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10 text-sm outline-none focus:ring-2 focus:ring-brand-600"
                />
              </div>
            </label>
          )}
          <label className="block">
            <span className="text-xs font-medium text-slate-600 dark:text-slate-300 mb-1 block">Email</span>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="mijoz@zaamineats.uz"
                className="w-full pl-10 pr-4 py-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10 text-sm outline-none focus:ring-2 focus:ring-brand-600"
              />
            </div>
          </label>
          <label className="block">
            <span className="text-xs font-medium text-slate-600 dark:text-slate-300 mb-1 block">Parol</span>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Kamida 6 ta belgi"
                className="w-full pl-10 pr-4 py-3 rounded-2xl bg-brand-50/70 dark:bg-white/5 border border-slate-200 dark:border-white/10 text-sm outline-none focus:ring-2 focus:ring-brand-600"
              />
            </div>
          </label>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 rounded-2xl bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white font-semibold text-sm shadow-float transition"
          >
            {loading ? "Tekshirilmoqda..." : mode === "login" ? "Kirish" : "Hisob yaratish"}
          </button>
        </form>

        <div className="mt-4 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
          <span className="flex items-center gap-1">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
            Token serverda tekshiriladi
          </span>
          <button
            type="button"
            onClick={() => {
              setMode(mode === "login" ? "register" : "login");
              setError("");
            }}
            className="font-semibold text-brand-600 dark:text-brand-400 hover:underline"
          >
            {mode === "login" ? "Ro'yxatdan o'tish" : "Kirishga qaytish"}
          </button>
        </div>
      </div>
    </div>
  );
};
