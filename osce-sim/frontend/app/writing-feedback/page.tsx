"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeftIcon } from "@heroicons/react/24/outline";
import { apiClient } from "@/lib/api";
import type { WritingFeedbackResponse } from "@/types/writing-feedback";
import WritingFeedbackDisplay from "@/components/writing-feedback/WritingFeedbackDisplay";

export default function WritingFeedbackPage() {
  const [studentWriting, setStudentWriting] = useState("");
  const [criteriaInput, setCriteriaInput] = useState("");
  const [customTitle, setCustomTitle] = useState("");
  const [assignmentContext, setAssignmentContext] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<WritingFeedbackResponse | null>(null);

  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    e.preventDefault();
    const text = e.clipboardData.getData('text/plain');
    const target = e.currentTarget;
    const start = target.selectionStart;
    const end = target.selectionEnd;
    const currentValue = target.id === "writing" ? studentWriting : assignmentContext;
    const setValue = target.id === "writing" ? setStudentWriting : setAssignmentContext;

    const newValue = currentValue.substring(0, start) + text + currentValue.substring(end);
    setValue(newValue);

    setTimeout(() => {
      target.selectionStart = target.selectionEnd = start + text.length;
    }, 0);
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setFeedback(null);

    try {
      // Parse criteria from comma-separated input
      const criteria = criteriaInput.split(',').map(c => c.trim()).filter(c => c.length > 0);

      if (criteria.length === 0) {
        throw new Error("Please enter at least one evaluation criterion");
      }

      const response = await apiClient.generateWritingFeedback({
        student_writing: studentWriting,
        criteria,
        title: customTitle || undefined,
        assignment_context: assignmentContext || undefined,
      });
      setFeedback(response);
    } catch (err) {
      console.error("Writing feedback generation error:", err);
      if (err instanceof Error) {
        setError(err.message);
      } else if (typeof err === 'string') {
        setError(err);
      } else {
        setError("Failed to generate writing feedback. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 to-blue-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-12">
        {/* Back Button */}
        <div className="mb-6">
          <Link
            href="/"
            className="inline-flex items-center text-indigo-600 dark:text-indigo-400 hover:text-indigo-700 dark:hover:text-indigo-300 transition-colors"
          >
            <ArrowLeftIcon className="h-5 w-5 mr-2" />
            Back to Home
          </Link>
        </div>

        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
            Writing Feedback Generator
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            AI-powered detailed feedback on student writing
          </p>
        </div>

        {/* Generator Form */}
        <div className="max-w-4xl mx-auto">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6">
              Generate Writing Feedback
            </h2>

            <form onSubmit={handleGenerate} className="space-y-6">
              {/* Student Writing */}
              <div>
                <label
                  htmlFor="writing"
                  className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
                >
                  Student Writing
                </label>
                <textarea
                  id="writing"
                  value={studentWriting}
                  onChange={(e) => setStudentWriting(e.target.value)}
                  onPaste={handlePaste}
                  placeholder="Paste the student's writing here..."
                  rows={10}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white resize-none"
                  required
                />
              </div>

              {/* Evaluation Criteria */}
              <div>
                <label
                  htmlFor="criteria"
                  className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
                >
                  Evaluation Criteria
                </label>
                <input
                  type="text"
                  id="criteria"
                  value={criteriaInput}
                  onChange={(e) => setCriteriaInput(e.target.value)}
                  placeholder="e.g., Clinical Reasoning, Medical Terminology, Patient Communication"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  required
                />
                <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
                  Enter criteria separated by commas
                </p>
              </div>

              {/* Assignment Context (Optional) */}
              <div>
                <label
                  htmlFor="context"
                  className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
                >
                  Assignment Context (Optional)
                </label>
                <textarea
                  id="context"
                  value={assignmentContext}
                  onChange={(e) => setAssignmentContext(e.target.value)}
                  onPaste={handlePaste}
                  placeholder="e.g., Case presentation on diabetes management"
                  rows={3}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white resize-none"
                />
              </div>

              {/* Custom Title (Optional) */}
              <div>
                <label
                  htmlFor="title"
                  className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2"
                >
                  Custom Title (Optional)
                </label>
                <input
                  type="text"
                  id="title"
                  value={customTitle}
                  onChange={(e) => setCustomTitle(e.target.value)}
                  placeholder="Leave blank to auto-generate"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                />
              </div>

              {/* Generate Button */}
              <button
                type="submit"
                disabled={loading || !studentWriting.trim() || !criteriaInput.trim()}
                className="w-full bg-indigo-600 hover:bg-indigo-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg
                      className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                      xmlns="http://www.w3.org/2000/svg"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                      ></circle>
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      ></path>
                    </svg>
                    Generating feedback...
                  </span>
                ) : (
                  "Generate Feedback"
                )}
              </button>
            </form>

            {/* Error Display */}
            {error && (
              <div className="mt-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                <p className="text-red-800 dark:text-red-200 font-medium">Error</p>
                <p className="text-red-600 dark:text-red-300 text-sm mt-1">{error}</p>
              </div>
            )}
          </div>

          {/* Writing Feedback Display */}
          {feedback && <WritingFeedbackDisplay feedback={feedback} />}
        </div>
      </div>
    </div>
  );
}
