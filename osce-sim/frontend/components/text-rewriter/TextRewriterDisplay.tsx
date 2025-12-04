"use client";

import type { TextRewriterResponse } from "@/types/text-rewriter";

interface TextRewriterDisplayProps {
  rewriter: TextRewriterResponse;
}

export default function TextRewriterDisplay({ rewriter }: TextRewriterDisplayProps) {
  const { output_data } = rewriter;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    const content = `
${output_data.title}

REWRITTEN TEXT
${output_data.rewritten_text}

SUMMARY OF CHANGES
${output_data.summary_of_changes}

KEY IMPROVEMENTS
${output_data.key_improvements.map((imp, i) => `${i + 1}. ${imp}`).join('\n')}

${output_data.section_comparisons ? `
DETAILED COMPARISONS
${output_data.section_comparisons.map(comp => `
${comp.section_name}

Original:
${comp.original_excerpt}

Rewritten:
${comp.rewritten_text}

Changes Made:
${comp.changes_made.map((c, i) => `${i + 1}. ${c}`).join('\n')}
`).join('\n')}` : ''}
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
      <div className="mb-8">
        <div className="flex justify-between items-start mb-4">
          <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
            {output_data.title}
          </h2>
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

      {/* Rewritten Text */}
      <section className="mb-8 bg-green-50 dark:bg-green-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-green-800 dark:text-green-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">✨</span>
          Rewritten Text
        </h3>
        <div className="bg-white dark:bg-gray-800 p-4 rounded-lg">
          <p className="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-wrap">
            {output_data.rewritten_text}
          </p>
        </div>
      </section>

      {/* Summary of Changes */}
      <section className="mb-8 bg-blue-50 dark:bg-blue-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-blue-800 dark:text-blue-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">📝</span>
          Summary of Changes
        </h3>
        <p className="text-blue-700 dark:text-blue-200 leading-relaxed whitespace-pre-wrap">
          {output_data.summary_of_changes}
        </p>
      </section>

      {/* Key Improvements */}
      <section className="mb-8 bg-purple-50 dark:bg-purple-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-purple-800 dark:text-purple-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">🎯</span>
          Key Improvements
        </h3>
        <ul className="space-y-2">
          {output_data.key_improvements.map((improvement, idx) => (
            <li key={idx} className="text-purple-700 dark:text-purple-200 flex items-start">
              <span className="mr-2 mt-1">✓</span>
              <span>{improvement}</span>
            </li>
          ))}
        </ul>
      </section>

      {/* Section Comparisons */}
      {output_data.section_comparisons && output_data.section_comparisons.length > 0 && (
        <section className="mb-8">
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
            <span className="text-2xl mr-2">🔄</span>
            Detailed Comparisons
          </h3>
          <div className="space-y-6">
            {output_data.section_comparisons.map((comparison, idx) => (
              <div key={idx} className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg">
                <h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  {comparison.section_name}
                </h4>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  {/* Original */}
                  <div className="bg-red-50 dark:bg-red-900/20 p-4 rounded-lg">
                    <h5 className="text-sm font-semibold text-red-800 dark:text-red-300 mb-2">
                      Original
                    </h5>
                    <p className="text-red-700 dark:text-red-200 text-sm whitespace-pre-wrap">
                      {comparison.original_excerpt}
                    </p>
                  </div>

                  {/* Rewritten */}
                  <div className="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg">
                    <h5 className="text-sm font-semibold text-green-800 dark:text-green-300 mb-2">
                      Rewritten
                    </h5>
                    <p className="text-green-700 dark:text-green-200 text-sm whitespace-pre-wrap">
                      {comparison.rewritten_text}
                    </p>
                  </div>
                </div>

                {/* Changes Made */}
                <div className="bg-white dark:bg-gray-800 p-4 rounded-lg">
                  <h5 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">
                    Changes Made:
                  </h5>
                  <ul className="space-y-1">
                    {comparison.changes_made.map((change, cIdx) => (
                      <li key={cIdx} className="text-gray-600 dark:text-gray-400 flex items-start text-sm">
                        <span className="mr-2 mt-1">→</span>
                        <span>{change}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Metadata */}
      <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400">
        <p>
          Generated with {rewriter.ai_provider} ({rewriter.ai_model}) in {rewriter.generation_time_ms}ms
        </p>
      </div>
    </div>
  );
}
