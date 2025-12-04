/**
 * Component to display generated worksheet with all sections
 */

import type { WorksheetResponse } from "@/types/worksheet";

interface WorksheetDisplayProps {
  worksheet: WorksheetResponse;
}

export default function WorksheetDisplay({ worksheet }: WorksheetDisplayProps) {
  const { output_data, ai_provider, ai_model, generation_time_ms } = worksheet;

  // Safety check: ensure output_data has all required fields
  if (!output_data || !output_data.fill_in_blank_questions || !output_data.multiple_choice_questions || !output_data.open_ended_questions) {
    return (
      <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-6">
        <p className="text-red-800 dark:text-red-200 font-medium">Invalid worksheet data</p>
        <p className="text-red-600 dark:text-red-300 text-sm mt-1">
          The worksheet data is incomplete or malformed. Please try generating again.
        </p>
      </div>
    );
  }

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    // Create a text version of the worksheet
    let content = `${output_data.title}\n${"=".repeat(output_data.title.length)}\n\n`;
    content += `Topic Overview:\n${output_data.topic_overview}\n\n`;

    content += `Fill in the Blank Questions:\n`;
    output_data.fill_in_blank_questions.forEach((q, i) => {
      content += `${i + 1}. ${q.question}\n`;
    });
    content += `\nWord Bank: ${output_data.word_bank.join(", ")}\n\n`;

    content += `Multiple Choice Questions:\n`;
    output_data.multiple_choice_questions.forEach((q, i) => {
      content += `${i + 1}. ${q.question}\n`;
      q.options.forEach((opt, j) => {
        content += `   ${String.fromCharCode(65 + j)}. ${opt.option}\n`;
      });
      content += `\n`;
    });

    content += `Open-Ended Questions:\n`;
    output_data.open_ended_questions.forEach((q, i) => {
      content += `${i + 1}. ${q.question}\n\n`;
    });

    content += `\n${"=".repeat(50)}\nANSWER KEY\n${"=".repeat(50)}\n\n`;

    content += `Fill in the Blank Answers:\n`;
    output_data.fill_in_blank_questions.forEach((q, i) => {
      content += `${i + 1}. ${q.answer}\n`;
    });

    content += `\nMultiple Choice Answers:\n`;
    output_data.multiple_choice_questions.forEach((q, i) => {
      const correctOption = q.options.find(opt => opt.is_correct);
      const answerIndex = q.options.indexOf(correctOption!);
      content += `${i + 1}. ${String.fromCharCode(65 + answerIndex)} - ${correctOption!.option}\n`;
      content += `   Explanation: ${q.explanation}\n\n`;
    });

    content += `\nOpen-Ended Sample Answers:\n`;
    output_data.open_ended_questions.forEach((q, i) => {
      content += `${i + 1}. ${q.sample_answer}\n\n`;
    });

    // Download as text file
    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${output_data.title.replace(/[^a-z0-9]/gi, "_").toLowerCase()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 print:shadow-none">
      {/* Header with actions */}
      <div className="flex justify-between items-start mb-8 print:hidden">
        <div>
          <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            {output_data.title}
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Generated with {ai_provider} ({ai_model}) in {(generation_time_ms / 1000).toFixed(1)}s
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={handlePrint}
            className="px-4 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-colors"
          >
            Print
          </button>
          <button
            onClick={handleExport}
            className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
          >
            Export
          </button>
        </div>
      </div>

      {/* Print-only header */}
      <div className="hidden print:block mb-8">
        <h1 className="text-4xl font-bold text-center mb-4">{output_data.title}</h1>
        <p className="text-center text-gray-600 mb-2">Name: ___________________ Date: ___________</p>
      </div>

      {/* Topic Overview */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
          Topic Overview
        </h3>
        <p className="text-gray-700 dark:text-gray-300 leading-relaxed whitespace-pre-wrap">
          {output_data.topic_overview}
        </p>
      </div>

      {/* Fill in the Blank */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Fill in the Blank
        </h3>
        <div className="space-y-4">
          {output_data.fill_in_blank_questions.map((q, idx) => (
            <div key={idx} className="flex gap-3">
              <span className="font-semibold text-gray-700 dark:text-gray-300 min-w-[2rem]">
                {idx + 1}.
              </span>
              <p className="text-gray-700 dark:text-gray-300 flex-1">{q.question}</p>
            </div>
          ))}
        </div>
        <div className="mt-4 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
          <p className="font-semibold text-gray-900 dark:text-white mb-2">Word Bank:</p>
          <p className="text-gray-700 dark:text-gray-300">
            {output_data.word_bank.join(", ")}
          </p>
        </div>
      </div>

      {/* Multiple Choice */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Multiple Choice
        </h3>
        <div className="space-y-6">
          {output_data.multiple_choice_questions.map((q, idx) => (
            <div key={idx}>
              <p className="font-semibold text-gray-900 dark:text-white mb-3">
                {idx + 1}. {q.question}
              </p>
              <div className="ml-6 space-y-2">
                {q.options.map((opt, choiceIdx) => (
                  <div key={choiceIdx} className="flex gap-2">
                    <span className="text-gray-700 dark:text-gray-300">
                      {String.fromCharCode(65 + choiceIdx)}.
                    </span>
                    <span className="text-gray-700 dark:text-gray-300">{opt.option}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Open-Ended Questions */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Open-Ended Questions
        </h3>
        <div className="space-y-6">
          {output_data.open_ended_questions.map((q, idx) => (
            <div key={idx}>
              <p className="font-semibold text-gray-900 dark:text-white mb-2">
                {idx + 1}. {q.question}
              </p>
              <div className="ml-6 h-24 border-b-2 border-gray-300 dark:border-gray-600 print:h-32" />
            </div>
          ))}
        </div>
      </div>

      {/* Answer Key Section */}
      <div className="border-t-4 border-gray-300 dark:border-gray-600 pt-8 mt-8 print:page-break-before">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6 text-center">
          Answer Key
        </h2>

        {/* Fill in the Blank Answers */}
        <div className="mb-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
            Fill in the Blank Answers
          </h3>
          <div className="space-y-2">
            {output_data.fill_in_blank_questions.map((q, idx) => (
              <div key={idx} className="flex gap-3">
                <span className="font-semibold text-gray-700 dark:text-gray-300 min-w-[2rem]">
                  {idx + 1}.
                </span>
                <span className="text-green-700 dark:text-green-400 font-semibold">
                  {q.answer}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Multiple Choice Answers */}
        <div className="mb-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
            Multiple Choice Answers
          </h3>
          <div className="space-y-4">
            {output_data.multiple_choice_questions.map((q, idx) => {
              const correctOption = q.options.find(opt => opt.is_correct);
              const answerIndex = q.options.indexOf(correctOption!);
              return (
                <div key={idx}>
                  <p className="font-semibold text-gray-900 dark:text-white">
                    {idx + 1}. {String.fromCharCode(65 + answerIndex)} - {correctOption?.option}
                  </p>
                  <p className="text-sm text-gray-600 dark:text-gray-400 ml-6 mt-1">
                    {q.explanation}
                  </p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Open-Ended Sample Answers */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
            Open-Ended Sample Answers
          </h3>
          <div className="space-y-4">
            {output_data.open_ended_questions.map((q, idx) => (
              <div key={idx}>
                <p className="font-semibold text-gray-900 dark:text-white mb-2">
                  {idx + 1}. {q.question}
                </p>
                <p className="text-gray-700 dark:text-gray-300 ml-6 whitespace-pre-wrap">
                  {q.sample_answer}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
