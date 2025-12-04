export interface ReportCardCommentData {
  title: string;
  overall_comment: string;
  strengths_highlighted: string[];
  growth_areas_mentioned: string[];
  tone: string;
  alternative_versions: string[] | null;
}

export interface ReportCardCommentRequest {
  student_name?: string;
  subject_area?: string;
  strengths: string[];
  growth_areas: string[];
  tone?: string;
  comment_length?: string;
  additional_context?: string;
  title?: string;
}

export interface ReportCardCommentResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: ReportCardCommentData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}
