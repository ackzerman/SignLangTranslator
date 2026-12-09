import React, { useRef, useState } from "react";
import {
  AlertCircle,
  FileVideo,
  Languages,
  RefreshCw,
  Sparkles,
  Trash2,
  UploadCloud,
} from "lucide-react";

const ALLOWED_EXTENSIONS = [".mp4", ".mov", ".avi", ".webm"];
const MAX_UPLOAD_SIZE_MB = Number(import.meta.env.VITE_MAX_UPLOAD_SIZE_MB || 100);
const MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024;

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function VideoUploadSection({
  selectedFile,
  previewUrl,
  isTranslating,
  onFileSelect,
  onRemoveFile,
  onTranslate,
  validationError,
  setValidationError,
  languages,
  targetLanguage,
  onTargetLanguageChange,
}) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const validateAndSelect = (file) => {
    if (!file) return;

    const lowerName = file.name.toLowerCase();
    const hasValidExt = ALLOWED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));

    if (!hasValidExt) {
      setValidationError(
        `Unsupported format. Please upload an MP4, MOV, AVI, or WebM video.`
      );
      return;
    }

    if (file.size === 0) {
      setValidationError("The selected video file is empty.");
      return;
    }

    if (file.size > MAX_UPLOAD_SIZE_BYTES) {
      setValidationError(
        `File exceeds the ${MAX_UPLOAD_SIZE_MB} MB size limit. Please choose a smaller video.`
      );
      return;
    }

    setValidationError("");
    onFileSelect(file);
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      validateAndSelect(file);
    }
    e.target.value = "";
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (isTranslating) return;
    const file = e.dataTransfer.files?.[0];
    if (file) {
      validateAndSelect(file);
    }
  };

  const triggerBrowse = () => {
    if (!isTranslating) {
      fileInputRef.current?.click();
    }
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
      <div className="mb-6 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-slate-900">
            Translate Sign Language
          </h2>
          <p className="mt-1.5 text-sm text-slate-600">
            Upload a video of sign language gestures and receive a translation.
          </p>
        </div>

        <div className="flex items-center gap-2.5 self-start sm:self-center">
          <label
            htmlFor="target-language-select"
            className="flex items-center gap-1.5 text-xs font-semibold text-slate-700"
          >
            <Languages className="h-4 w-4 text-indigo-600" />
            <span>Language</span>
          </label>
          <select
            id="target-language-select"
            value={targetLanguage}
            onChange={(e) => onTargetLanguageChange(e.target.value)}
            disabled={isTranslating}
            className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800 transition-colors focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {languages.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.name === lang.native_name
                  ? lang.name
                  : `${lang.name} (${lang.native_name})`}
              </option>
            ))}
          </select>
        </div>
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept=".mp4,.mov,.avi,.webm,video/mp4,video/quicktime,video/x-msvideo,video/webm"
        onChange={handleFileChange}
        className="hidden"
        disabled={isTranslating}
      />

      {!selectedFile ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            if (!isTranslating) setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={triggerBrowse}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              triggerBrowse();
            }
          }}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-14 text-center transition-colors ${
            isDragging
              ? "border-indigo-500 bg-indigo-50/50"
              : "border-slate-200 bg-slate-50/60 hover:border-indigo-300 hover:bg-slate-50"
          }`}
        >
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl border border-slate-200 bg-white text-indigo-600 shadow-sm">
            <UploadCloud className="h-6 w-6" />
          </div>
          <p className="text-sm font-medium text-slate-900">
            Drag and drop your sign language video here
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Supports MP4, MOV, AVI, and WebM (max {MAX_UPLOAD_SIZE_MB} MB)
          </p>
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              triggerBrowse();
            }}
            className="mt-5 inline-flex items-center rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 shadow-sm transition-colors hover:bg-slate-50"
          >
            Browse Files
          </button>
        </div>
      ) : (
        <div className="space-y-5">
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-slate-950">
            {previewUrl && (
              <video
                src={previewUrl}
                controls
                playsInline
                className="mx-auto max-h-80 w-full object-contain"
              />
            )}
          </div>

          <div className="flex flex-col justify-between gap-4 rounded-xl border border-slate-200 bg-slate-50/70 p-4 sm:flex-row sm:items-center">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg border border-slate-200 bg-white text-indigo-600">
                <FileVideo className="h-5 w-5" />
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-slate-900">
                  {selectedFile.name}
                </p>
                <p className="text-xs text-slate-500">
                  {formatFileSize(selectedFile.size)}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={triggerBrowse}
                disabled={isTranslating}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Replace</span>
              </button>
              <button
                type="button"
                onClick={onRemoveFile}
                disabled={isTranslating}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-rose-600 transition-colors hover:border-rose-200 hover:bg-rose-50 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span>Remove</span>
              </button>
            </div>
          </div>

          <button
            type="button"
            onClick={onTranslate}
            disabled={isTranslating || !selectedFile}
            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 py-3.5 text-sm font-semibold text-white shadow-sm transition-all hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Sparkles className="h-4 w-4" />
            <span>{isTranslating ? "Translating..." : "Translate Video"}</span>
          </button>
        </div>
      )}

      {validationError && (
        <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50/80 px-4 py-3 text-xs text-rose-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{validationError}</span>
        </div>
      )}

      <p className="mt-5 text-center text-xs text-slate-500">
        For best results, use a clear video with visible signing gestures and minimal
        background obstruction.
      </p>
    </div>
  );
}
