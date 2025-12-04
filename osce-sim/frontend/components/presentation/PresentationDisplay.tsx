"use client";

import type { PresentationResponse } from "@/types/presentation";

interface PresentationDisplayProps {
  presentation: PresentationResponse;
}

export default function PresentationDisplay({ presentation }: PresentationDisplayProps) {
  const { output_data } = presentation;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    const content = `
${output_data.title}
${output_data.subtitle || ''}

LEARNING OBJECTIVES
${output_data.learning_objectives.map((obj, i) => `${i + 1}. ${obj}`).join('\n')}

SLIDES
${output_data.slides.map(slide => `
SLIDE ${slide.slide_number}: ${slide.title}
${slide.content.map(c => `• ${c}`).join('\n')}
${slide.speaker_notes ? `\nSpeaker Notes: ${slide.speaker_notes}` : ''}
`).join('\n')}

KEY TAKEAWAYS
${output_data.key_takeaways.map((t, i) => `${i + 1}. ${t}`).join('\n')}

${output_data.references.length > 0 ? `REFERENCES\n${output_data.references.map((r, i) => `${i + 1}. ${r}`).join('\n')}` : ''}
    `.trim();

    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${output_data.title.replace(/\s+/g, '_')}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8">
      {/* Header */}
      <div className="mb-8 text-center">
        <div className="flex justify-between items-start mb-4">
          <div className="flex-1">
            <h2 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              {output_data.title}
            </h2>
            {output_data.subtitle && (
              <p className="text-xl text-gray-600 dark:text-gray-400">
                {output_data.subtitle}
              </p>
            )}
          </div>
          <div className="flex gap-2">
            <button
              onClick={handlePrint}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors text-sm"
            >
              Print
            </button>
            <button
              onClick={handleExport}
              className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors text-sm"
            >
              Export
            </button>
          </div>
        </div>
      </div>

      {/* Learning Objectives */}
      <section className="mb-8 bg-blue-50 dark:bg-blue-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-blue-800 dark:text-blue-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">🎯</span>
          Learning Objectives
        </h3>
        <ul className="space-y-2">
          {output_data.learning_objectives.map((obj, idx) => (
            <li key={idx} className="text-blue-700 dark:text-blue-200 flex items-start">
              <span className="mr-2 mt-1">{idx + 1}.</span>
              <span>{obj}</span>
            </li>
          ))}
        </ul>
      </section>

      {/* Slides */}
      <section className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
          <span className="text-2xl mr-2">📊</span>
          Slides ({output_data.slides.length} total)
        </h3>
        <div className="space-y-6">
          {output_data.slides.map((slide) => (
            <div key={slide.slide_number} className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg border-l-4 border-indigo-500">
              <div className="flex items-start justify-between mb-3">
                <h4 className="text-lg font-semibold text-gray-900 dark:text-white">
                  Slide {slide.slide_number}: {slide.title}
                </h4>
                <span className="px-3 py-1 bg-indigo-100 dark:bg-indigo-900 text-indigo-800 dark:text-indigo-200 rounded-full text-sm font-semibold">
                  #{slide.slide_number}
                </span>
              </div>
              <ul className="space-y-2 mb-4">
                {slide.content.map((point, idx) => (
                  <li key={idx} className="text-gray-700 dark:text-gray-300 flex items-start">
                    <span className="mr-2 mt-1">•</span>
                    <span>{point}</span>
                  </li>
                ))}
              </ul>
              {slide.speaker_notes && (
                <div className="bg-white dark:bg-gray-800 p-4 rounded-lg mt-4">
                  <h5 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">
                    🎤 Speaker Notes:
                  </h5>
                  <p className="text-gray-600 dark:text-gray-400 text-sm whitespace-pre-wrap">
                    {slide.speaker_notes}
                  </p>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* Key Takeaways */}
      <section className="mb-8 bg-green-50 dark:bg-green-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-green-800 dark:text-green-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">✨</span>
          Key Takeaways
        </h3>
        <ul className="space-y-2">
          {output_data.key_takeaways.map((takeaway, idx) => (
            <li key={idx} className="text-green-700 dark:text-green-200 flex items-start">
              <span className="mr-2 mt-1">✓</span>
              <span>{takeaway}</span>
            </li>
          ))}
        </ul>
      </section>

      {/* References */}
      {output_data.references.length > 0 && (
        <section className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg">
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
            <span className="text-2xl mr-2">📚</span>
            References
          </h3>
          <ul className="space-y-2">
            {output_data.references.map((ref, idx) => (
              <li key={idx} className="text-gray-700 dark:text-gray-300 flex items-start text-sm">
                <span className="mr-2 mt-1">[{idx + 1}]</span>
                <span>{ref}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {/* Metadata */}
      <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400">
        <p>
          Generated with {presentation.ai_provider} ({presentation.ai_model}) in {presentation.generation_time_ms}ms
        </p>
      </div>
    </div>
  );
}
