import React from "react";
import { Cpu, MessageSquareText, Upload } from "lucide-react";

const STEPS = [
  {
    number: "01",
    title: "Upload Video",
    description: "Upload a video containing sign language gestures.",
    icon: Upload,
  },
  {
    number: "02",
    title: "AI Recognition",
    description:
      "Our trained machine learning model analyzes video frames and identifies sign language gestures.",
    icon: Cpu,
  },
  {
    number: "03",
    title: "English Translation",
    description:
      "The recognized signs are converted into readable English sentences.",
    icon: MessageSquareText,
  },
];

export default function HowItWorksSection() {
  return (
    <section
      id="how-it-works"
      className="border-t border-slate-100 bg-slate-50/60 py-20 sm:py-24"
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-3xl font-bold tracking-tight text-slate-900">
            How It Works
          </h2>
          <p className="mt-3 text-sm text-slate-600 sm:text-base">
            From raw sign language video to readable English in three steps.
          </p>
        </div>

        <div className="mt-12 grid gap-6 sm:grid-cols-3">
          {STEPS.map((step) => {
            const Icon = step.icon;
            return (
              <div
                key={step.number}
                className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition-shadow hover:shadow-md"
              >
                <div className="flex items-center justify-between">
                  <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                    <Icon className="h-5 w-5" />
                  </span>
                  <span className="text-xs font-semibold tracking-wider text-slate-400">
                    {step.number}
                  </span>
                </div>
                <h3 className="mt-5 text-base font-semibold text-slate-900">
                  {step.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">
                  {step.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
