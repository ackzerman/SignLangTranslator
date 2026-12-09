import React from "react";
import { ArrowDown, PlayCircle } from "lucide-react";

export default function HeroSection() {
  return (
    <section
      id="home"
      className="border-b border-slate-100 bg-gradient-to-b from-slate-50/70 to-white py-20 sm:py-28"
    >
      <div className="mx-auto max-w-4xl px-4 text-center sm:px-6 lg:px-8">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-200/80 bg-indigo-50/70 px-3.5 py-1 text-xs font-medium text-indigo-700">
          <span>Breaking Communication Barriers Through Technology</span>
        </div>

        <h1 className="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl lg:text-6xl">
          Every Gesture Has a Voice.
        </h1>

        <p className="mx-auto mt-6 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
          Translate sign language into English with the power of machine learning.
          Upload a video and let SignBridge bridge the communication gap.
        </p>

        <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row sm:gap-4">
          <a
            href="#translate"
            className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition-all hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 sm:w-auto"
          >
            <span>Start Translating</span>
            <ArrowDown className="h-4 w-4" />
          </a>

          <a
            href="#how-it-works"
            className="inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-6 py-3 text-sm font-semibold text-slate-700 shadow-sm transition-all hover:border-slate-300 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-slate-300 focus:ring-offset-2 sm:w-auto"
          >
            <PlayCircle className="h-4 w-4 text-slate-500" />
            <span>How It Works</span>
          </a>
        </div>
      </div>
    </section>
  );
}
