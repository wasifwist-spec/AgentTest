"use client";

import type { ReportCardCommentResponse } from "@/types/report-card-comment";

interface ReportCardCommentDisplayProps {
  comment: ReportCardCommentResponse;
}

export default function ReportCardCommentDisplay({ comment }: ReportCardCommentDisplayProps) {
  const { output_data } = comment;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    const content = `
${output_data.title}

REPORT CARD COMMENT
${output_data.overall_comment}

TONE: ${output_data.tone}

STRENGTHS HIGHLIGHTED
${output_data.strengths_highlighted.map((s, i) => `${i + 1}. ${s}`).join('\n')}

GROWTH AREAS MENTIONED
${output_data.growth_areas_mentioned.map((g, i) => `${i + 1}. ${g}`).join('\n')}

${output_data.alternative_versions && output_data.alternative_versions.length > 0 ? `
ALTERNATIVE VERSIONS
${output_data.alternative_versions.map((v, i) => `\nVersion ${i + 1}:\n${v}`).join('\n')}
` : ''}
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

  const handleCopy = () => {
    navigator.clipboard.writeText(output_data.overall_comment);
    alert('Comment copied to clipboard!');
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
              onClick={handleCopy}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors text-sm"
            >
              Copy
            </button>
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
        <div className="inline-block px-4 py-2 bg-purple-100 dark:bg-purple-900 rounded-lg">
          <span className="text-sm font-semibold text-purple-700 dark:text-purple-300">
            Tone: {output_data.tone}
          </span>
        </div>
      </div>

      {/* Main Comment */}
      <section className="mb-8 bg-blue-50 dark:bg-blue-900/20 p-6 rounded-lg border-l-4 border-blue-500">
        <h3 className="text-xl font-semibold text-blue-800 dark:text-blue-300 mb-4 flex items-center">
          <span className="text-2xl mr-2">📝</span>
          Report Card Comment
        </h3>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg">
          <p className="text-gray-800 dark:text-gray-200 text-lg leading-relaxed whitespace-pre-wrap">
            {output_data.overall_comment}
          </p>
        </div>
      </section>

      {/* Strengths and Growth Areas */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Strengths */}
        <section className="bg-green-50 dark:bg-green-900/20 p-6 rounded-lg">
          <h3 className="text-lg font-semibold text-green-800 dark:text-green-300 mb-4 flex items-center">
            <span className="text-2xl mr-2">✨</span>
            Strengths Highlighted
          </h3>
          <ul className="space-y-2">
            {output_data.strengths_highlighted.map((strength, idx) => (
              <li key={idx} className="text-green-700 dark:text-green-200 flex items-start">
                <span className="mr-2 mt-1">✓</span>
                <span>{strength}</span>
              </li>
            ))}
          </ul>
        </section>

        {/* Growth Areas */}
        <section className="bg-amber-50 dark:bg-amber-900/20 p-6 rounded-lg">
          <h3 className="text-lg font-semibold text-amber-800 dark:text-amber-300 mb-4 flex items-center">
            <span className="text-2xl mr-2">🎯</span>
            Growth Areas Mentioned
          </h3>
          <ul className="space-y-2">
            {output_data.growth_areas_mentioned.map((area, idx) => (
              <li key={idx} className="text-amber-700 dark:text-amber-200 flex items-start">
                <span className="mr-2 mt-1">→</span>
                <span>{area}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      {/* Alternative Versions */}
      {output_data.alternative_versions && output_data.alternative_versions.length > 0 && (
        <section className="mb-8">
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
            <span className="text-2xl mr-2">🔄</span>
            Alternative Versions
          </h3>
          <div className="space-y-4">
            {output_data.alternative_versions.map((version, idx) => (
              <div key={idx} className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg">
                <div className="flex justify-between items-start mb-3">
                  <h4 className="text-lg font-semibold text-gray-900 dark:text-white">
                    Version {idx + 1}
                  </h4>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(version);
                      alert(`Version ${idx + 1} copied to clipboard!`);
                    }}
                    className="px-3 py-1 bg-indigo-600 hover:bg-indigo-700 text-white rounded text-sm transition-colors"
                  >
                    Copy
                  </button>
                </div>
                <p className="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-wrap">
                  {version}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Metadata */}
      <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400">
        <p>
          Generated with {comment.ai_provider} ({comment.ai_model}) in {comment.generation_time_ms}ms
        </p>
      </div>
    </div>
  );
}
