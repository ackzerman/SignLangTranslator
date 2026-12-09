import React from "react";
import { Hand } from "lucide-react";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className="border-t border-slate-200/80 bg-slate-50/50 py-10">
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 sm:flex-row sm:px-6 lg:px-8">
        <div className="flex items-center gap-2.5">
          <span className="flex h-7 w-7 items-center justify-center rounded-md bg-indigo-600 text-white">
            <Hand className="h-4 w-4" />
          </span>
          <span className="text-sm font-semibold text-slate-900">SignBridge</span>
          <span className="hidden text-slate-300 sm:inline">•</span>
          <span className="text-xs text-slate-500">
            Bridging communication through technology.
          </span>
        </div>

        <p className="text-xs text-slate-500">
          &copy; {year} SignBridge. Final-Year Engineering Project.
        </p>
      </div>
    </footer>
  );
}
