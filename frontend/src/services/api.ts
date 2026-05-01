import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ChatResponse {
  response: string;
  citations: Array<{ source: string; text: string }>;
  metadata: {
    request_id: string;
    retrieval_time: number;
    generation_time: number;
    total_time: number;
    tokens_per_second: number;
    model: string;
  };
}

export interface EditResponse {
  request_id: string;
  result: string;
  metadata: {
    action: string;
    generation_time: number;
    total_time: number;
    tokens_per_second: number;
    model: string;
  };
}

export interface ContextUsage {
  context_window: number;
  document_tokens: number;
  rag_tokens: number;
  total_tokens: number;
  usage_percentage: number;
}

export interface Document {
  id: string;
  filename: string;
  created_at: string;
}

export const ApiService = {
  async getModels(): Promise<string[]> {
    try {
      const response = await api.get('/models');
      return response.data.models;
    } catch (error) {
      console.error('Failed to fetch models:', error);
      return ['llama3', 'mistral'];
    }
  },

  async chat(message: string, model: string, documentContext?: string): Promise<ChatResponse> {
    const response = await api.post('/chat', {
      message,
      model,
      document_context: documentContext,
    });
    return response.data;
  },

  async editText(text: string, action: 'summarize' | 'improve', model: string): Promise<EditResponse> {
    const response = await api.post('/edit', {
      text,
      action,
      model,
    });
    return response.data;
  },

  async uploadDocument(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async getDocuments(): Promise<Document[]> {
    const response = await api.get('/documents');
    return response.data.documents;
  },

  async deleteDocument(docId: string): Promise<void> {
    await api.delete(`/documents/${docId}`);
  },

  async getContextUsage(documentLength: number, model: string): Promise<ContextUsage> {
    const response = await api.get('/context-usage', {
      params: {
        document_length: documentLength,
        model,
      },
    });
    return response.data;
  },

  async healthCheck(): Promise<any> {
    const response = await api.get('/health');
    return response.data;
  },
};
