export interface RubricLevel {
  level_name: string;
  points: number;
  description: string;
}

export interface RubricCriterion {
  criterion_name: string;
  weight: number | null;
  levels: RubricLevel[];
}

export interface RubricData {
  title: string;
  assignment_description: string;
  criteria: RubricCriterion[];
  total_points: number;
  grading_scale: string | null;
  instructions: string;
}

export interface RubricRequest {
  assignment_description: string;
  num_criteria?: number;
  num_levels?: number;
  total_points?: number;
  title?: string;
}

export interface RubricResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: RubricData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}
