"use client";

import type { LessonPlanResponse } from "@/types/lesson-plan";

interface LessonPlanDisplayProps {
  lessonPlan: LessonPlanResponse;
}

export default function LessonPlanDisplay({ lessonPlan }: LessonPlanDisplayProps) {
  const { output_data } = lessonPlan;

  const handlePrint = () => {
    window.print();
  };

  const handleExport = () => {
    // Create a text version of the lesson plan
    let content = `${output_data.title}\n${"=".repeat(output_data.title.length)}\n\n`;
    content += `Grade Level: ${output_data.grade_level}\n`;
    content += `Duration: ${output_data.duration}\n\n`;

    content += `LEARNING OBJECTIVES:\n`;
    output_data.learning_objectives.forEach((obj, i) => {
      content += `${i + 1}. ${obj}\n`;
    });
    content += `\n`;

    content += `KEY CONCEPTS:\n`;
    output_data.key_concepts.forEach((concept, i) => {
      content += `${i + 1}. ${concept}\n`;
    });
    content += `\n`;

    content += `MATERIALS NEEDED:\n`;
    output_data.materials_needed.forEach((material, i) => {
      content += `- ${material}\n`;
    });
    content += `\n`;

    content += `OPENING/HOOK:\n${output_data.opening}\n\n`;
    content += `LECTURE CONTENT:\n${output_data.lecture_content}\n\n`;

    content += `VIDEO SUGGESTIONS:\n`;
    output_data.video_suggestions.forEach((video, i) => {
      content += `${i + 1}. ${video}\n`;
    });
    content += `\n`;

    content += `STUDENT ENGAGEMENT ACTIVITIES:\n`;
    output_data.student_engagement_activities.forEach((activity, i) => {
      content += `${i + 1}. ${activity}\n`;
    });
    content += `\n`;

    content += `GUIDED PRACTICE:\n${output_data.guided_practice}\n\n`;
    content += `INDEPENDENT PRACTICE:\n${output_data.independent_practice}\n\n`;
    content += `CLOSING:\n${output_data.closing}\n\n`;
    content += `HOMEWORK:\n${output_data.homework}\n\n`;

    content += `ASSESSMENT STRATEGIES:\n`;
    output_data.assessment_strategies.forEach((strategy, i) => {
      content += `${i + 1}. ${strategy}\n`;
    });
    content += `\n`;

    content += `DIFFERENTIATION TIPS:\n`;
    output_data.differentiation_tips.forEach((tip, i) => {
      content += `${i + 1}. ${tip}\n`;
    });

    // Download as text file
    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${output_data.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()}_lesson_plan.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-8 print:shadow-none">
      {/* Action Buttons */}
      <div className="flex justify-end gap-4 mb-6 print:hidden">
        <button
          onClick={handleExport}
          className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
        >
          Export as Text
        </button>
        <button
          onClick={handlePrint}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
        >
          Print Lesson Plan
        </button>
      </div>

      {/* Header */}
      <div className="mb-8 pb-6 border-b-2 border-gray-200 dark:border-gray-700">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
          {output_data.title}
        </h2>
        <div className="flex gap-6 text-sm text-gray-600 dark:text-gray-400">
          <div>
            <span className="font-semibold">Grade Level:</span> {output_data.grade_level}
          </div>
          <div>
            <span className="font-semibold">Duration:</span> {output_data.duration}
          </div>
        </div>
      </div>

      {/* Learning Objectives */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🎯</span> Learning Objectives
        </h3>
        <ul className="space-y-2">
          {output_data.learning_objectives.map((obj, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="font-semibold text-blue-600 dark:text-blue-400 min-w-[2rem]">
                {idx + 1}.
              </span>
              <span className="text-gray-700 dark:text-gray-300">{obj}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Key Concepts */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">💡</span> Key Concepts
        </h3>
        <div className="flex flex-wrap gap-2">
          {output_data.key_concepts.map((concept, idx) => (
            <span
              key={idx}
              className="px-3 py-1 bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 rounded-full text-sm"
            >
              {concept}
            </span>
          ))}
        </div>
      </div>

      {/* Materials Needed */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">📦</span> Materials Needed
        </h3>
        <ul className="list-disc list-inside space-y-1 text-gray-700 dark:text-gray-300">
          {output_data.materials_needed.map((material, idx) => (
            <li key={idx}>{material}</li>
          ))}
        </ul>
      </div>

      {/* Opening */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🚀</span> Opening / Hook
        </h3>
        <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
          {output_data.opening}
        </p>
      </div>

      {/* Lecture Content */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">📚</span> Lecture Content
        </h3>
        <div className="bg-gray-50 dark:bg-gray-700 p-6 rounded-lg">
          <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
            {output_data.lecture_content}
          </p>
        </div>
      </div>

      {/* Video Suggestions */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🎥</span> Video Suggestions
        </h3>
        <ul className="space-y-2">
          {output_data.video_suggestions.map((video, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="font-semibold text-purple-600 dark:text-purple-400 min-w-[2rem]">
                {idx + 1}.
              </span>
              <span className="text-gray-700 dark:text-gray-300">{video}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Student Engagement Activities */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🙋</span> Student Engagement Activities
        </h3>
        <div className="grid gap-4 md:grid-cols-2">
          {output_data.student_engagement_activities.map((activity, idx) => (
            <div key={idx} className="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg border border-green-200 dark:border-green-800">
              <div className="font-semibold text-green-800 dark:text-green-300 mb-2">
                Activity {idx + 1}
              </div>
              <p className="text-gray-700 dark:text-gray-300 text-sm">{activity}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Guided Practice */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">👥</span> Guided Practice
        </h3>
        <div className="bg-yellow-50 dark:bg-yellow-900/20 p-6 rounded-lg border border-yellow-200 dark:border-yellow-800">
          <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
            {output_data.guided_practice}
          </p>
        </div>
      </div>

      {/* Independent Practice */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">✍️</span> Independent Practice
        </h3>
        <div className="bg-orange-50 dark:bg-orange-900/20 p-6 rounded-lg border border-orange-200 dark:border-orange-800">
          <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
            {output_data.independent_practice}
          </p>
        </div>
      </div>

      {/* Closing */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🎬</span> Closing / Summary
        </h3>
        <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
          {output_data.closing}
        </p>
      </div>

      {/* Homework */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">📝</span> Homework
        </h3>
        <div className="bg-indigo-50 dark:bg-indigo-900/20 p-6 rounded-lg border border-indigo-200 dark:border-indigo-800">
          <p className="text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
            {output_data.homework}
          </p>
        </div>
      </div>

      {/* Assessment Strategies */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">📊</span> Assessment Strategies
        </h3>
        <ul className="space-y-2">
          {output_data.assessment_strategies.map((strategy, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="font-semibold text-red-600 dark:text-red-400 min-w-[2rem]">
                {idx + 1}.
              </span>
              <span className="text-gray-700 dark:text-gray-300">{strategy}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Differentiation Tips */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4 flex items-center">
          <span className="mr-2">🎨</span> Differentiation Tips
        </h3>
        <ul className="space-y-2">
          {output_data.differentiation_tips.map((tip, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="font-semibold text-teal-600 dark:text-teal-400 min-w-[2rem]">
                {idx + 1}.
              </span>
              <span className="text-gray-700 dark:text-gray-300">{tip}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Footer */}
      <div className="mt-8 pt-6 border-t-2 border-gray-200 dark:border-gray-700 text-center text-sm text-gray-500 dark:text-gray-400">
        <p>Generated by EdAI Educator Portal</p>
        <p className="mt-1">
          AI Provider: {lessonPlan.ai_provider || "N/A"} • Model: {lessonPlan.ai_model || "N/A"}
        </p>
        {lessonPlan.generation_time_ms && (
          <p className="mt-1">Generation Time: {(lessonPlan.generation_time_ms / 1000).toFixed(2)}s</p>
        )}
      </div>
    </div>
  );
}
