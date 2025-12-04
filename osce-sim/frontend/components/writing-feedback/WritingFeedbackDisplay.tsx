"use client";

import type { WritingFeedbackResponse } from "@/types/writing-feedback";

interface WritingFeedbackDisplayProps {
  feedback: WritingFeedbackResponse;
}

export default function WritingFeedbackDisplay({ feedback }: WritingFeedbackDisplayProps) {
  const { output_data } = feedback;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    const content = `
WRITING FEEDBACK
${output_data.title}

OVERALL SUMMARY
${output_data.overall_summary}

STRENGTHS
${output_data.strengths.map((s, i) => `${i + 1}. ${s}`).join('\n')}

AREAS FOR IMPROVEMENT
${output_data.areas_for_improvement.map((a, i) => `${i + 1}. ${a}`).join('\n')}

DETAILED FEEDBACK
${output_data.criterion_feedback.map(cf => `
${cf.criterion_name}${cf.score ? ` (${cf.score}/10)` : ''}
${cf.feedback}

Suggestions:
${cf.suggestions.map((s, i) => `${i + 1}. ${s}`).join('\n')}
`).join('\n')}

${output_data.overall_score ? `OVERALL SCORE: ${output_data.overall_score}/100\n` : ''}
RECOMMENDATIONS
${output_data.recommendations}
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
        {output_data.overall_score && (
          <div className="inline-block px-4 py-2 bg-indigo-100 dark:bg-indigo-900 rounded-lg">
            <span className="text-2xl font-bold text-indigo-700 dark:text-indigo-300">
              Overall Score: {output_data.overall_score}/100
            </span>
          </div>
        )}
      </div>

      {/* Overall Summary */}
      <section className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3 flex items-center">
          <span className="text-2xl mr-2">📝</span>
          Overall Summary
        </h3>
        <p className="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-wrap">
          {output_data.overall_summary}
        </p>
      </section>

      {/* Strengths and Areas for Improvement */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Strengths */}
        <section className="bg-green-50 dark:bg-green-900/20 p-6 rounded-lg">
          <h3 className="text-lg font-semibold text-green-800 dark:text-green-300 mb-4 flex items-center">
            <span className="text-2xl mr-2">✅</span>
            Strengths
          </h3>
          <ul className="space-y-2">
            {output_data.strengths.map((strength, idx) => (
              <li key={idx} className="text-green-700 dark:text-green-200 flex items-start">
                <span className="mr-2 mt-1">•</span>
                <span>{strength}</span>
              </li>
            ))}
          </ul>
        </section>

        {/* Areas for Improvement */}
        <section className="bg-orange-50 dark:bg-orange-900/20 p-6 rounded-lg">
          <h3 className="text-lg font-semibold text-orange-800 dark:text-orange-300 mb-4 flex items-center">
            <span className="text-2xl mr-2">🎯</span>
            Areas for Improvement
          </h3>
          <ul className="space-y-2">
            {output_data.areas_for_improvement.map((area, idx) => (
              <li key={idx} className="text-orange-700 dark:text-orange-200 flex items-start">
                <span className="mr-2 mt-1">•</span>
                <span>{area}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      {/* Detailed Criterion Feedback */}
      <section className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="text-2xl mr-2">📊</span>
          Detailed Feedback
        </h3>
        <div className="space-y-6">
          {output_data.criterion_feedback.map((criterion, idx) => (
            <div key={idx} className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg">
              <div className="flex justify-between items-start mb-3">
                <h4 className="text-lg font-semibold text-gray-900 dark:text-white">
                  {criterion.criterion_name}
                </h4>
                {criterion.score && (
                  <span className="px-3 py-1 bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 rounded-full text-sm font-semibold">
                    {criterion.score}/10
                  </span>
                )}
              </div>
              <p className="text-gray-700 dark:text-gray-300 mb-4 whitespace-pre-wrap">
                {criterion.feedback}
              </p>
              <div className="bg-white dark:bg-gray-800 p-4 rounded-lg">
                <h5 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">
                  Suggestions for Improvement:
                </h5>
                <ul className="space-y-2">
                  {criterion.suggestions.map((suggestion, sIdx) => (
                    <li key={sIdx} className="text-gray-600 dark:text-gray-400 flex items-start text-sm">
                      <span className="mr-2 mt-1">→</span>
                      <span>{suggestion}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Recommendations */}
      <section className="bg-purple-50 dark:bg-purple-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-purple-800 dark:text-purple-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">💡</span>
          Next Steps & Recommendations
        </h3>
        <p className="text-purple-700 dark:text-purple-200 leading-relaxed whitespace-pre-wrap">
          {output_data.recommendations}
        </p>
      </section>

      {/* Metadata */}
      <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400">
        <p>
          Generated with {feedback.ai_provider} ({feedback.ai_model}) in {feedback.generation_time_ms}ms
        </p>
      </div>
    </div>
  );
}
