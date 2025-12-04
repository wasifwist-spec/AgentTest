export interface FeedbackCriterion {
  criterion_name: string;
  score: number | null;
  feedback: string;
  suggestions: string[];
}

export interface WritingFeedbackData {
  title: string;
  overall_summary: string;
  strengths: string[];
  areas_for_improvement: string[];
  criterion_feedback: FeedbackCriterion[];
  overall_score: number | null;
  recommendations: string;
}

export interface WritingFeedbackRequest {
  student_writing: string;
  criteria: string[];
  title?: string;
  assignment_context?: string;
}

export interface WritingFeedbackResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: WritingFeedbackData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}
