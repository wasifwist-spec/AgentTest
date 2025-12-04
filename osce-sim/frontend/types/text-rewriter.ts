export interface RewrittenSection {
  section_name: string;
  original_excerpt: string;
  rewritten_text: string;
  changes_made: string[];
}

export interface TextRewriterData {
  title: string;
  rewritten_text: string;
  summary_of_changes: string;
  key_improvements: string[];
  section_comparisons: RewrittenSection[] | null;
}

export interface TextRewriterRequest {
  original_text: string;
  rewrite_criteria: string[];
  target_audience?: string;
  preserve_meaning?: boolean;
  title?: string;
}

export interface TextRewriterResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: TextRewriterData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}
