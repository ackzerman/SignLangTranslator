import React from "react";
import { AlertTriangle, Loader2 } from "lucide-react";

const STAGES = [
  "Processing video frames...",
  "Analyzing sign language gestures...",
  "Generating English translation...",
];

export default function ProcessingStatus({ isTranslating, error }) {
  if (!isTranslating && !error) return null;

  if (error) {
    return (
      <div className="mt-6 flex items-start gap-3 rounded-2xl border border-rose-200 bg-rose-50/70 p-5 text-sm text-rose-800 shadow-sm">
        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
        <div>
          <p className="font-semibold text-rose-900">Translation could not be completed</p>
          <p className="mt-1 text-rose-700">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="mt-6 rounded-2xl border border-indigo-100 bg-indigo-50/40 p-6 shadow-sm">
      <div className="flex items-center gap-3">
        <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
        <p className="text-sm font-semibold text-slate-900">
          Running SignBridge ML Inference
        </p>
      </div>
      <ul className="mt-4 space-y-2 border-l-2 border-indigo-200 pl-4">
        {STAGES.map((stage) => (
          <li key={stage} className="text-xs font-medium text-slate-600">
            {stage}
          </li>
        ))}
      </ul>
    </div>
  );
}
