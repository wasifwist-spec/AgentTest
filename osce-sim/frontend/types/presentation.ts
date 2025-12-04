export interface PresentationSlide {
  slide_number: number;
  title: string;
  content: string[];
  speaker_notes: string | null;
}

export interface PresentationData {
  title: string;
  subtitle: string | null;
  learning_objectives: string[];
  slides: PresentationSlide[];
  key_takeaways: string[];
  references: string[];
}

export interface PresentationRequest {
  topic: string;
  input_information?: string;
  youtube_urls?: string[];
  num_slides?: number;
  title?: string;
}

export interface PresentationResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: PresentationData;
  ai_provider: string | null;
  ai_model: string | null;
  generation_time_ms: number | null;
  created_at: string;
}
