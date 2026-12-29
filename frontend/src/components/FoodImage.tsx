import React, { useState } from "react";

interface FoodImageProps {
  src: string;
  alt: string;
  className?: string;
}

export const FoodImage: React.FC<FoodImageProps> = ({ src, alt, className = "" }) => {
  const [failed, setFailed] = useState(false);

  if (failed || !src) {
    return (
      <div
        className={`flex items-center justify-center bg-gradient-to-br from-brand-50 to-brand-100 dark:from-[#0D1E38] dark:to-[#132B4F] text-brand-600 dark:text-brand-200 ${className}`}
        aria-label={alt}
      >
        <img src="/brand/logo-round.png" alt="" className="w-12 h-12 opacity-60 rounded-full" />
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      loading="lazy"
      onError={() => setFailed(true)}
      className={`object-cover ${className}`}
    />
  );
};
