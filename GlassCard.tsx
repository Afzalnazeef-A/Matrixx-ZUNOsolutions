import React from "react";
import { motion } from "framer-motion";

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  hoverGlow?: boolean;
}

export const GlassCard: React.FC<GlassCardProps> = ({
  children,
  className = "",
  hoverGlow = false,
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={`glass-panel rounded-2xl p-5 transition-all duration-200 ${
        hoverGlow ? "hover:border-cyan-400/40 hover:shadow-[0_0_35px_rgba(34,211,238,0.14)]" : ""
      } ${className}`}
    >
      {children}
    </motion.div>
  );
};
