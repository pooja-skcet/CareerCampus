import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8080/api'
});

export type AnalyzeResponse = {
  score: number;
  matchedSkills: string[];
  missingSkills: string[];
  suggestions: string[];
  aiTip: string;
  resumeSummary: string;
  jobSummary: string;
};

export async function analyze(form: {
  jobDescription: string;
  resumeText: string;
  jobFile?: File | null;
  resumeFile?: File | null;
}): Promise<AnalyzeResponse> {
  const data = new FormData();
  data.append('jobDescription', form.jobDescription);
  data.append('resumeText', form.resumeText);
  if (form.jobFile) data.append('jobFile', form.jobFile);
  if (form.resumeFile) data.append('resumeFile', form.resumeFile);

  const res = await api.post<AnalyzeResponse>('/analyze', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return res.data;
}

export async function askQuestion(payload: {
  question: string;
  resumeSummary: string;
  jobSummary: string;
}): Promise<string> {
  const res = await api.post<{ answer: string }>('/qa', payload);
  return res.data.answer;
}

