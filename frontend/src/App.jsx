import React, { useEffect, useRef, useState } from "react";
import Navbar from "./components/Navbar";
import HeroSection from "./components/HeroSection";
import VideoUploadSection from "./components/VideoUploadSection";
import ProcessingStatus from "./components/ProcessingStatus";
import TranslationResult from "./components/TranslationResult";
import HowItWorksSection from "./components/HowItWorksSection";
import AboutSection from "./components/AboutSection";
import Footer from "./components/Footer";
import { fetchSupportedLanguages, translateVideo } from "./services/api";

const DEFAULT_LANGUAGES = [
  { code: "en", name: "English", native_name: "English" },
  { code: "hi", name: "Hindi", native_name: "हिन्दी" },
  { code: "ta", name: "Tamil", native_name: "தமிழ்" },
  { code: "te", name: "Telugu", native_name: "తెలుగు" },
  { code: "kn", name: "Kannada", native_name: "ಕನ್ನಡ" },
  { code: "ml", name: "Malayalam", native_name: "മലയാളം" },
  { code: "bn", name: "Bengali", native_name: "বাংলা" },
  { code: "mr", name: "Marathi", native_name: "मराठी" },
  { code: "gu", name: "Gujarati", native_name: "ગુજરાતી" },
  { code: "pa", name: "Punjabi", native_name: "ਪੰਜਾਬੀ" },
  { code: "ur", name: "Urdu", native_name: "اردو" },
];

export default function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [isTranslating, setIsTranslating] = useState(false);
  const [translationResult, setTranslationResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [validationError, setValidationError] = useState("");
  const [languages, setLanguages] = useState(DEFAULT_LANGUAGES);
  const [targetLanguage, setTargetLanguage] = useState("en");

  const abortControllerRef = useRef(null);

  useEffect(() => {
    fetchSupportedLanguages()
      .then((data) => {
        if (Array.isArray(data?.languages) && data.languages.length > 0) {
          setLanguages(data.languages);
        }
      })
      .catch(() => {
        // Keep fallback DEFAULT_LANGUAGES if backend is still starting up
      });
  }, []);

  useEffect(() => {
    if (!selectedFile) {
      setPreviewUrl("");
      return;
    }
    const objectUrl = URL.createObjectURL(selectedFile);
    setPreviewUrl(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [selectedFile]);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    setTranslationResult(null);
    setErrorMessage("");
    setValidationError("");
  };

  const handleRemoveFile = () => {
    if (isTranslating) return;
    setSelectedFile(null);
    setTranslationResult(null);
    setErrorMessage("");
    setValidationError("");
  };

  const handleTranslate = async () => {
    if (!selectedFile || isTranslating) return;

    setIsTranslating(true);
    setErrorMessage("");
    setTranslationResult(null);

    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const result = await translateVideo(
        selectedFile,
        targetLanguage,
        controller.signal
      );
      setTranslationResult(result);
    } catch (err) {
      if (err.name !== "AbortError") {
        setErrorMessage(
          err.message || "Unable to translate the video. Please try again."
        );
      }
    } finally {
      setIsTranslating(false);
      abortControllerRef.current = null;
    }
  };

  const handleReset = () => {
    if (isTranslating) return;
    setSelectedFile(null);
    setTranslationResult(null);
    setErrorMessage("");
    setValidationError("");
  };

  return (
    <div className="flex min-h-screen flex-col bg-white text-slate-900">
      <Navbar />

      <main className="flex-1">
        <HeroSection />

        <section id="translate" className="py-16 sm:py-20">
          <div className="mx-auto max-w-3xl px-4 sm:px-6 lg:px-8">
            <VideoUploadSection
              selectedFile={selectedFile}
              previewUrl={previewUrl}
              isTranslating={isTranslating}
              onFileSelect={handleFileSelect}
              onRemoveFile={handleRemoveFile}
              onTranslate={handleTranslate}
              validationError={validationError}
              setValidationError={setValidationError}
              languages={languages}
              targetLanguage={targetLanguage}
              onTargetLanguageChange={setTargetLanguage}
            />

            <ProcessingStatus
              isTranslating={isTranslating}
              error={errorMessage}
            />

            <TranslationResult
              result={translationResult}
              onReset={handleReset}
              languages={languages}
            />
          </div>
        </section>

        <HowItWorksSection />
        <AboutSection />
      </main>

      <Footer />
    </div>
  );
}
