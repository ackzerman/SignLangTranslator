import React, { useState } from "react";
import { Check, Clock, Copy, RotateCcw, Sparkles } from "lucide-react";

export default function TranslationResult({ result, onReset, languages = [] }) {
  const [copied, setCopied] = useState(false);

  if (!result) return null;

  const langInfo = languages.find((l) => l.code === result.target_language);
  const langLabel = langInfo
    ? langInfo.name === langInfo.native_name
      ? langInfo.name
      : `${langInfo.name} (${langInfo.native_name})`
    : null;

  const handleCopy = async () => {
    if (!result.translation) return;
    try {
      await navigator.clipboard.writeText(result.translation);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API may be unavailable in non-HTTPS contexts
    }
  };

  return (
    <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2">
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
            <Sparkles className="h-4 w-4" />
          </span>
          <h3 className="text-lg font-semibold text-slate-900">Your Translation</h3>
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500">
          {langLabel && (
            <span className="rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-1 font-medium text-indigo-700">
              {langLabel}
            </span>
          )}
          {typeof result.confidence === "number" && (
            <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 font-medium text-slate-700">
              Confidence: {(result.confidence * 100).toFixed(1)}%
            </span>
          )}
          {typeof result.processing_time === "number" && (
            <span className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 font-medium text-slate-700">
              <Clock className="h-3 w-3 text-slate-400" />
              {result.processing_time.toFixed(2)}s
            </span>
          )}
        </div>
      </div>

      <p className="mt-5 text-xl font-medium leading-relaxed text-slate-900 sm:text-2xl">
        {result.translation}
      </p>

      {result.english_translation &&
        result.target_language &&
        result.target_language !== "en" && (
          <p className="mt-2 text-sm text-slate-500">
            <span className="font-medium text-slate-600">English:</span>{" "}
            {result.english_translation}
          </p>
        )}

      {Array.isArray(result.glosses) && result.glosses.length > 0 && (
        <div className="mt-5 rounded-xl border border-slate-100 bg-slate-50/70 p-4">
          <p className="text-xs font-medium uppercase tracking-wider text-slate-500">
            Recognized Gloss Sequence
          </p>
          <div className="mt-2 flex flex-wrap gap-2">
            {result.glosses.map((gloss, idx) => (
              <span
                key={`${gloss}-${idx}`}
                className="rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700"
              >
                {gloss}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="mt-6 flex flex-col gap-3 sm:flex-row">
        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-xs font-semibold text-slate-700 shadow-sm transition-colors hover:bg-slate-50"
        >
          {copied ? (
            <>
              <Check className="h-4 w-4 text-emerald-600" />
              <span>Copied</span>
            </>
          ) : (
            <>
              <Copy className="h-4 w-4 text-slate-500" />
              <span>Copy Translation</span>
            </>
          )}
        </button>

        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-slate-900 px-4 py-2.5 text-xs font-semibold text-white shadow-sm transition-colors hover:bg-slate-800"
        >
          <RotateCcw className="h-4 w-4" />
          <span>Translate Another Video</span>
        </button>
      </div>
    </div>
  );
}
