"use client";

import type { RubricResponse } from "@/types/rubric";

interface RubricDisplayProps {
  rubric: RubricResponse;
}

export default function RubricDisplay({ rubric }: RubricDisplayProps) {
  const { output_data } = rubric;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    const content = `
${output_data.title}

ASSIGNMENT DESCRIPTION
${output_data.assignment_description}

TOTAL POINTS: ${output_data.total_points}

${output_data.grading_scale ? `GRADING SCALE\n${output_data.grading_scale}\n` : ''}

INSTRUCTIONS
${output_data.instructions}

RUBRIC CRITERIA

${output_data.criteria.map(criterion => `
${criterion.criterion_name}${criterion.weight ? ` (${criterion.weight}%)` : ''}

${criterion.levels.map(level => `
${level.level_name} - ${level.points} points
${level.description}
`).join('\n')}
`).join('\n')}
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
        <div className="inline-block px-4 py-2 bg-emerald-100 dark:bg-emerald-900 rounded-lg">
          <span className="text-xl font-bold text-emerald-700 dark:text-emerald-300">
            Total Points: {output_data.total_points}
          </span>
        </div>
      </div>

      {/* Assignment Description */}
      <section className="mb-8 bg-blue-50 dark:bg-blue-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-blue-800 dark:text-blue-300 mb-3 flex items-center">
          <span className="text-2xl mr-2">📋</span>
          Assignment Description
        </h3>
        <p className="text-blue-700 dark:text-blue-200 whitespace-pre-wrap">
          {output_data.assignment_description}
        </p>
      </section>

      {/* Instructions */}
      <section className="mb-8 bg-purple-50 dark:bg-purple-900/20 p-6 rounded-lg">
        <h3 className="text-xl font-semibold text-purple-800 dark:text-purple-300 mb-3 flex items-center">
          <span className="text-2xl mr-2">📖</span>
          Instructions
        </h3>
        <p className="text-purple-700 dark:text-purple-200 whitespace-pre-wrap">
          {output_data.instructions}
        </p>
      </section>

      {/* Grading Scale */}
      {output_data.grading_scale && (
        <section className="mb-8 bg-yellow-50 dark:bg-yellow-900/20 p-6 rounded-lg">
          <h3 className="text-xl font-semibold text-yellow-800 dark:text-yellow-300 mb-3 flex items-center">
            <span className="text-2xl mr-2">📊</span>
            Grading Scale
          </h3>
          <p className="text-yellow-700 dark:text-yellow-200 whitespace-pre-wrap">
            {output_data.grading_scale}
          </p>
        </section>
      )}

      {/* Rubric Criteria */}
      <section>
        <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6 flex items-center">
          <span className="text-2xl mr-2">✅</span>
          Rubric Criteria
        </h3>
        <div className="space-y-8">
          {output_data.criteria.map((criterion, idx) => (
            <div key={idx} className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-lg">
              <div className="flex justify-between items-start mb-4">
                <h4 className="text-xl font-semibold text-gray-900 dark:text-white">
                  {criterion.criterion_name}
                </h4>
                {criterion.weight && (
                  <span className="px-3 py-1 bg-indigo-100 dark:bg-indigo-900 text-indigo-800 dark:text-indigo-200 rounded-full text-sm font-semibold">
                    {criterion.weight}%
                  </span>
                )}
              </div>

              {/* Levels Table */}
              <div className="overflow-x-auto">
                <table className="w-full border-collapse">
                  <thead>
                    <tr className="bg-gray-200 dark:bg-gray-600">
                      <th className="border border-gray-300 dark:border-gray-500 px-4 py-2 text-left text-sm font-semibold text-gray-900 dark:text-white">
                        Level
                      </th>
                      <th className="border border-gray-300 dark:border-gray-500 px-4 py-2 text-left text-sm font-semibold text-gray-900 dark:text-white">
                        Points
                      </th>
                      <th className="border border-gray-300 dark:border-gray-500 px-4 py-2 text-left text-sm font-semibold text-gray-900 dark:text-white">
                        Description
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {criterion.levels.map((level, levelIdx) => (
                      <tr key={levelIdx} className={levelIdx % 2 === 0 ? 'bg-white dark:bg-gray-700' : 'bg-gray-50 dark:bg-gray-750'}>
                        <td className="border border-gray-300 dark:border-gray-500 px-4 py-3 font-medium text-gray-900 dark:text-white">
                          {level.level_name}
                        </td>
                        <td className="border border-gray-300 dark:border-gray-500 px-4 py-3 text-gray-700 dark:text-gray-300">
                          <span className="font-semibold">{level.points}</span>
                        </td>
                        <td className="border border-gray-300 dark:border-gray-500 px-4 py-3 text-gray-700 dark:text-gray-300">
                          {level.description}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Metadata */}
      <div className="mt-8 pt-6 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400">
        <p>
          Generated with {rubric.ai_provider} ({rubric.ai_model}) in {rubric.generation_time_ms}ms
        </p>
      </div>
    </div>
  );
}
