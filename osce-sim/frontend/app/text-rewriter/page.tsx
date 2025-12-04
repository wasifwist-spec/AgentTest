"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeftIcon } from "@heroicons/react/24/outline";
import { apiClient } from "@/lib/api";
import type { TextRewriterResponse } from "@/types/text-rewriter";
import TextRewriterDisplay from "@/components/text-rewriter/TextRewriterDisplay";

export default function TextRewriterPage() {
  const [originalText, setOriginalText] = useState("");
  const [criteriaInput, setCriteriaInput] = useState("");
  const [targetAudience, setTargetAudience] = useState("");
  const [preserveMeaning, setPreserveMeaning] = useState(true);
  const [customTitle, setCustomTitle] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [rewriter, setRewriter] = useState<TextRewriterResponse | null>(null);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setRewriter(null);

    try {
      const criteria = criteriaInput.split(',').map(c => c.trim()).filter(c => c.length > 0);

      if (criteria.length === 0) {
        throw new Error("Please enter at least one rewriting criterion");
      }

      const response = await apiClient.rewriteText({
        original_text: originalText,
        rewrite_criteria: criteria,
        target_audience: targetAudience || undefined,
        preserve_meaning: preserveMeaning,
        title: customTitle || undefined,
      });
      setRewriter(response);
    } catch (err) {
      console.error("Text rewriter error:", err);
      if (err instanceof Error) {
        setError(err.message);
      } else if (typeof err === 'string') {
        setError(err);
      } else {
        setError("Failed to rewrite text. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-12">
        <div className="mb-6">
          <Link
            href="/"
            className="inline-flex items-center text-amber-600 dark:text-amber-400 hover:text-amber-700 dark:hover:text-amber-300 transition-colors"
          >
            <ArrowLeftIcon className="h-5 w-5 mr-2" />
            Back to Home
          </Link>
        </div>

        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
            Text Rewriter
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            AI-powered text improvement and rewriting
          </p>
        </div>

        <div className="max-w-4xl mx-auto">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6">
              Rewrite Text
            </h2>

            <form onSubmit={handleGenerate} className="space-y-6">
              <div>
                <label htmlFor="text" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Original Text
                </label>
                <textarea
                  id="text"
                  value={originalText}
                  onChange={(e) => setOriginalText(e.target.value)}
                  placeholder="Paste the text you want to rewrite..."
                  rows={10}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-transparent dark:bg-gray-700 dark:text-white resize-none"
                  required
                />
              </div>

              <div>
                <label htmlFor="criteria" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Rewriting Criteria
                </label>
                <input
                  type="text"
                  id="criteria"
                  value={criteriaInput}
                  onChange={(e) => setCriteriaInput(e.target.value)}
                  placeholder="e.g., More concise, Professional tone, Simpler language, Add medical terminology"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  required
                />
                <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
                  Enter criteria separated by commas
                </p>
              </div>

              <div>
                <label htmlFor="audience" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Target Audience (Optional)
                </label>
                <input
                  type="text"
                  id="audience"
                  value={targetAudience}
                  onChange={(e) => setTargetAudience(e.target.value)}
                  placeholder="e.g., Medical students, Patients, Healthcare professionals"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                />
              </div>

              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="preserve"
                  checked={preserveMeaning}
                  onChange={(e) => setPreserveMeaning(e.target.checked)}
                  className="h-4 w-4 text-amber-600 focus:ring-amber-500 border-gray-300 rounded"
                />
                <label htmlFor="preserve" className="ml-2 block text-sm text-gray-700 dark:text-gray-300">
                  Preserve core meaning/message
                </label>
              </div>

              <div>
                <label htmlFor="title" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Custom Title (Optional)
                </label>
                <input
                  type="text"
                  id="title"
                  value={customTitle}
                  onChange={(e) => setCustomTitle(e.target.value)}
                  placeholder="Leave blank to auto-generate"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                />
              </div>

              <button
                type="submit"
                disabled={loading || !originalText.trim() || !criteriaInput.trim()}
                className="w-full bg-amber-600 hover:bg-amber-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Rewriting text...
                  </span>
                ) : (
                  "Rewrite Text"
                )}
              </button>
            </form>

            {error && (
              <div className="mt-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                <p className="text-red-800 dark:text-red-200 font-medium">Error</p>
                <p className="text-red-600 dark:text-red-300 text-sm mt-1">{error}</p>
              </div>
            )}
          </div>

          {rewriter && <TextRewriterDisplay rewriter={rewriter} />}
        </div>
      </div>
    </div>
  );
}
