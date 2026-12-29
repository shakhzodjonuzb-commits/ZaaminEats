import React from "react";

interface BrandLogoProps {
  size?: "sm" | "md" | "lg";
  variant?: "mark" | "round";
  subtitle?: string;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({ size = "md", variant = "mark", subtitle }) => {
  const dim = size === "sm" ? "w-8 h-8" : size === "lg" ? "w-12 h-12" : "w-9 h-9";
  const src = variant === "round" ? "/brand/logo-round.png" : "/brand/logo-mark.png";
  return (
    <div className="flex items-center gap-2.5 select-none">
      <div className={`${dim} rounded-xl bg-white p-0.5 shadow-sm border border-brand-100 dark:border-white/10 shrink-0 overflow-hidden`}>
        <img src={src} alt="ZaaminEats" className="w-full h-full object-contain" />
      </div>
      <div className="leading-tight">
        <div className="font-extrabold tracking-tight text-brand-900 dark:text-white text-base">
          Zaamin<span className="text-brand-600 dark:text-brand-500">Eats</span>
        </div>
        {subtitle && (
          <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">{subtitle}</div>
        )}
      </div>
    </div>
  );
};
