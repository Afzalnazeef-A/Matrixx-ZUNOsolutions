import React from "react";

interface MatrixxLogoProps {
  size?: number;
  showWordmark?: boolean;
}

export const MatrixxLogo: React.FC<MatrixxLogoProps> = ({ size = 36, showWordmark = true }) => {
  return (
    <div className="inline-flex items-center gap-3 select-none" data-testid="matrixx-logo">
      <svg
        width={size}
        height={size}
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="drop-shadow-[0_0_12px_rgba(34,211,238,0.45)]"
      >
        <defs>
          <linearGradient id="mxGrad" x1="4" y1="4" x2="44" y2="44" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#22D3EE" />
            <stop offset="55%" stopColor="#3B82F6" />
            <stop offset="100%" stopColor="#EC4899" />
          </linearGradient>
        </defs>
        {/* Outer hexagonal shield */}
        <polygon
          points="24,3 42,13.5 42,34.5 24,45 6,34.5 6,13.5"
          stroke="url(#mxGrad)"
          strokeWidth="2.2"
          fill="#070D1D"
        />
        {/* Inner geometric network M-nodes */}
        <path
          d="M14 31V17L24 25L34 17V31"
          stroke="url(#mxGrad)"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {/* Wireless pulse arcs */}
        <path
          d="M19 12.5C22 10.5 26 10.5 29 12.5"
          stroke="#22D3EE"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
        <circle cx="14" cy="17" r="2.2" fill="#22D3EE" />
        <circle cx="34" cy="17" r="2.2" fill="#EC4899" />
        <circle cx="24" cy="25" r="2.4" fill="#3B82F6" />
        <circle cx="14" cy="31" r="2" fill="#22D3EE" />
        <circle cx="34" cy="31" r="2" fill="#EC4899" />
      </svg>
      {showWordmark && (
        <div className="flex flex-col leading-none">
          <span className="text-lg font-bold tracking-[0.2em] bg-gradient-to-r from-cyan-300 via-blue-400 to-fuchsia-400 bg-clip-text text-transparent">
            MATRIXX
          </span>
          <span className="text-[10px] font-mono uppercase tracking-[0.22em] text-cyan-400/70">
            Wi-Fi Defense AI
          </span>
        </div>
      )}
    </div>
  );
};
