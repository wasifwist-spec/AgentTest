/**
 * TypeScript types for Lesson Plan module.
 * Matches backend schemas from src/schemas/lesson_plan.py
 */

export interface LessonPlanData {
  title: string;
  grade_level: string;
  duration: string;
  learning_objectives: string[];
  key_concepts: string[];
  materials_needed: string[];
  opening: string;
  lecture_content: string;
  video_suggestions: string[];
  student_engagement_activities: string[];
  guided_practice: string;
  independent_practice: string;
  closing: string;
  homework: string;
  assessment_strategies: string[];
  differentiation_tips: string[];
}

export interface LessonPlanGenerateRequest {
  topic_input: string;
  title?: string;
  grade_level?: string;
  duration?: string;
}

export interface LessonPlanResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: LessonPlanData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}

export interface APIError {
  detail: string | object;
}
