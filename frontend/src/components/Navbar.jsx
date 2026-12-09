import React from "react";
import { Hand } from "lucide-react";

export default function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/85 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <a
          href="#home"
          className="flex items-center gap-2.5 text-slate-900 transition-opacity hover:opacity-85"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white shadow-sm">
            <Hand className="h-5 w-5" />
          </span>
          <span className="text-lg font-semibold tracking-tight">SignBridge</span>
        </a>

        <nav className="flex items-center gap-6 text-sm font-medium text-slate-600 sm:gap-8">
          <a href="#home" className="transition-colors hover:text-slate-900">
            Home
          </a>
          <a href="#how-it-works" className="transition-colors hover:text-slate-900">
            How It Works
          </a>
          <a href="#about" className="transition-colors hover:text-slate-900">
            About
          </a>
        </nav>
      </div>
    </header>
  );
}
