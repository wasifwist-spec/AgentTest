/**
 * TypeScript types for Worksheet API
 * Matches backend schemas from src/schemas/worksheet.py
 */

export interface FillInBlankQuestion {
  question: string;
  answer: string;
}

export interface MultipleChoiceOption {
  option: string;
  is_correct: boolean;
}

export interface MultipleChoiceQuestion {
  question: string;
  options: MultipleChoiceOption[];
  explanation: string;
}

export interface OpenEndedQuestion {
  question: string;
  sample_answer: string;
  grading_criteria: string;
}

export interface WorksheetData {
  title: string;
  topic_overview: string;
  fill_in_blank_questions: FillInBlankQuestion[];
  word_bank: string[];
  multiple_choice_questions: MultipleChoiceQuestion[];
  open_ended_questions: OpenEndedQuestion[];
}

export interface WorksheetGenerateRequest {
  topic_input: string;
  title?: string;
}

export interface WorksheetResponse {
  id: string;
  title: string;
  content_type: string;
  status: string;
  output_data: WorksheetData;
  ai_provider: string;
  ai_model: string;
  generation_time_ms: number;
  created_at: string;
}

export interface APIError {
  detail: string;
}
