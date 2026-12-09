import React from "react";

export default function AboutSection() {
  return (
    <section id="about" className="border-t border-slate-100 bg-white py-20 sm:py-24">
      <div className="mx-auto max-w-3xl px-4 text-center sm:px-6 lg:px-8">
        <h2 className="text-3xl font-bold tracking-tight text-slate-900">
          Technology That Connects People
        </h2>
        <p className="mt-5 text-base leading-relaxed text-slate-600 sm:text-lg">
          SignBridge is a machine-learning-based sign language translation system
          designed to make communication more accessible. By combining computer
          vision and deep learning, the application transforms sign language videos
          into readable English text.
        </p>
      </div>
    </section>
  );
}
