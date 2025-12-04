"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeftIcon } from "@heroicons/react/24/outline";
import { apiClient } from "@/lib/api";
import type { ReportCardCommentResponse } from "@/types/report-card-comment";
import ReportCardCommentDisplay from "@/components/report-card-comment/ReportCardCommentDisplay";

export default function ReportCardCommentPage() {
  const [studentName, setStudentName] = useState("");
  const [subjectArea, setSubjectArea] = useState("");
  const [strengthsInput, setStrengthsInput] = useState("");
  const [growthAreasInput, setGrowthAreasInput] = useState("");
  const [tone, setTone] = useState("encouraging");
  const [commentLength, setCommentLength] = useState("medium");
  const [additionalContext, setAdditionalContext] = useState("");
  const [customTitle, setCustomTitle] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [comment, setComment] = useState<ReportCardCommentResponse | null>(null);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setComment(null);

    try {
      const strengths = strengthsInput.split(',').map(s => s.trim()).filter(s => s.length > 0);
      const growthAreas = growthAreasInput.split(',').map(g => g.trim()).filter(g => g.length > 0);

      if (strengths.length === 0 || growthAreas.length === 0) {
        throw new Error("Please enter at least one strength and one growth area");
      }

      const response = await apiClient.generateReportCardComment({
        student_name: studentName || undefined,
        subject_area: subjectArea || undefined,
        strengths,
        growth_areas: growthAreas,
        tone,
        comment_length: commentLength,
        additional_context: additionalContext || undefined,
        title: customTitle || undefined,
      });
      setComment(response);
    } catch (err) {
      console.error("Report card comment generation error:", err);
      if (err instanceof Error) {
        setError(err.message);
      } else if (typeof err === 'string') {
        setError(err);
      } else {
        setError("Failed to generate report card comment. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-50 to-rose-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-12">
        <div className="mb-6">
          <Link
            href="/"
            className="inline-flex items-center text-pink-600 dark:text-pink-400 hover:text-pink-700 dark:hover:text-pink-300 transition-colors"
          >
            <ArrowLeftIcon className="h-5 w-5 mr-2" />
            Back to Home
          </Link>
        </div>

        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
            Report Card Comment Generator
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            AI-powered personalized report card comments
          </p>
        </div>

        <div className="max-w-4xl mx-auto">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 mb-8">
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6">
              Generate Report Card Comment
            </h2>

            <form onSubmit={handleGenerate} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="name" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Student Name (Optional)
                  </label>
                  <input
                    type="text"
                    id="name"
                    value={studentName}
                    onChange={(e) => setStudentName(e.target.value)}
                    placeholder="Leave blank to use 'the student'"
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  />
                </div>

                <div>
                  <label htmlFor="subject" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Subject Area (Optional)
                  </label>
                  <input
                    type="text"
                    id="subject"
                    value={subjectArea}
                    onChange={(e) => setSubjectArea(e.target.value)}
                    placeholder="e.g., Clinical Skills, Anatomy"
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="strengths" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Student Strengths
                </label>
                <input
                  type="text"
                  id="strengths"
                  value={strengthsInput}
                  onChange={(e) => setStrengthsInput(e.target.value)}
                  placeholder="e.g., Strong diagnostic skills, Excellent bedside manner, Thorough documentation"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  required
                />
                <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
                  Enter strengths separated by commas
                </p>
              </div>

              <div>
                <label htmlFor="growth" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Growth Areas
                </label>
                <input
                  type="text"
                  id="growth"
                  value={growthAreasInput}
                  onChange={(e) => setGrowthAreasInput(e.target.value)}
                  placeholder="e.g., Time management, Differential diagnosis, Patient history taking"
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  required
                />
                <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
                  Enter growth areas separated by commas
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="tone" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Tone
                  </label>
                  <select
                    id="tone"
                    value={tone}
                    onChange={(e) => setTone(e.target.value)}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  >
                    <option value="encouraging">Encouraging</option>
                    <option value="constructive">Constructive</option>
                    <option value="formal">Formal</option>
                    <option value="supportive">Supportive</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="length" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Comment Length
                  </label>
                  <select
                    id="length"
                    value={commentLength}
                    onChange={(e) => setCommentLength(e.target.value)}
                    className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                  >
                    <option value="brief">Brief (2-3 sentences)</option>
                    <option value="medium">Medium (4-6 sentences)</option>
                    <option value="detailed">Detailed (7-10 sentences)</option>
                  </select>
                </div>
              </div>

              <div>
                <label htmlFor="context" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Additional Context (Optional)
                </label>
                <textarea
                  id="context"
                  value={additionalContext}
                  onChange={(e) => setAdditionalContext(e.target.value)}
                  placeholder="Any specific achievements, incidents, or context to mention..."
                  rows={3}
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white resize-none"
                />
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
                  className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                />
              </div>

              <button
                type="submit"
                disabled={loading || !strengthsInput.trim() || !growthAreasInput.trim()}
                className="w-full bg-pink-600 hover:bg-pink-700 disabled:bg-gray-400 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Generating comment...
                  </span>
                ) : (
                  "Generate Comment"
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

          {comment && <ReportCardCommentDisplay comment={comment} />}
        </div>
      </div>
    </div>
  );
}
