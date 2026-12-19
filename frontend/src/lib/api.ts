import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

// In Vercel:
// - Server-side: BACKEND_URL is injected at runtime via service binding.
// - Browser-side: use same-origin `/api/v1`, routed to `backend` by vercel.json rewrites.
// Locally without `vercel dev`: set NEXT_PUBLIC_API_URL (e.g., http://localhost:8000).
const API_BASE_URL =
  typeof window === 'undefined'
    ? `${process.env.BACKEND_URL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1`
    : process.env.NEXT_PUBLIC_API_URL
      ? `${process.env.NEXT_PUBLIC_API_URL}/api/v1`
      : '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Token management
let accessToken: string | null = null;
let refreshToken: string | null = null;

export function setTokens(access: string, refresh: string) {
  accessToken = access;
  refreshToken = refresh;
  if (typeof window !== 'undefined') {
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
  }
}

export function getAccessToken(): string | null {
  if (accessToken) return accessToken;
  if (typeof window !== 'undefined') {
    return localStorage.getItem('access_token');
  }
  return null;
}

export function getRefreshToken(): string | null {
  if (refreshToken) return refreshToken;
  if (typeof window !== 'undefined') {
    return localStorage.getItem('refresh_token');
  }
  return null;
}

export function clearTokens() {
  accessToken = null;
  refreshToken = null;
  if (typeof window !== 'undefined') {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }
}

// Request interceptor to add auth header
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = getAccessToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
let isRefreshing = false;
let failedQueue: Array<{
  resolve: (token: string) => void;
  reject: (error: Error) => void;
}> = [];

const processQueue = (error: Error | null, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token!);
    }
  });
  failedQueue = [];
};

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers!.Authorization = `Bearer ${token}`;
            return api(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const refresh = getRefreshToken();
        if (!refresh) throw new Error('No refresh token');

        const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
          refresh_token: refresh,
        });

        const { access_token, refresh_token } = response.data;
        setTokens(access_token, refresh_token);

        processQueue(null, access_token);
        originalRequest.headers!.Authorization = `Bearer ${access_token}`;
        return api(originalRequest);
      } catch (err) {
        processQueue(err as Error, null);
        clearTokens();
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
        return Promise.reject(err);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

// API functions
export const authApi = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  refresh: (refresh_token: string) =>
    api.post('/auth/refresh', { refresh_token }),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
};

export const profileApi = {
  get: () => api.get('/profile'),
  create: (data: any) => api.post('/profile', data),
  update: (data: any) => api.patch('/profile', data),
  // Skills
  listSkills: (category?: string) => api.get('/profile/skills', { params: { category } }),
  createSkill: (data: any) => api.post('/profile/skills', data),
  updateSkill: (id: string, data: any) => api.patch(`/profile/skills/${id}`, data),
  deleteSkill: (id: string) => api.delete(`/profile/skills/${id}`),
  // Experience
  listExperience: () => api.get('/profile/experience'),
  createExperience: (data: any) => api.post('/profile/experience', data),
  updateExperience: (id: string, data: any) => api.patch(`/profile/experience/${id}`, data),
  deleteExperience: (id: string) => api.delete(`/profile/experience/${id}`),
  // Education
  listEducation: () => api.get('/profile/education'),
  createEducation: (data: any) => api.post('/profile/education', data),
  updateEducation: (id: string, data: any) => api.patch(`/profile/education/${id}`, data),
  deleteEducation: (id: string) => api.delete(`/profile/education/${id}`),
  // Certifications
  listCertifications: () => api.get('/profile/certifications'),
  createCertification: (data: any) => api.post('/profile/certifications', data),
  updateCertification: (id: string, data: any) => api.patch(`/profile/certifications/${id}`, data),
  deleteCertification: (id: string) => api.delete(`/profile/certifications/${id}`),
  // Projects
  listProjects: () => api.get('/profile/projects'),
  createProject: (data: any) => api.post('/profile/projects', data),
  updateProject: (id: string, data: any) => api.patch(`/profile/projects/${id}`, data),
  deleteProject: (id: string) => api.delete(`/profile/projects/${id}`),
};

export const resumeApi = {
  list: () => api.get('/resumes'),
  create: (data: any) => api.post('/resumes', data),
  get: (id: string) => api.get(`/resumes/${id}`),
  update: (id: string, data: any) => api.patch(`/resumes/${id}`, data),
  delete: (id: string) => api.delete(`/resumes/${id}`),
  setMaster: (id: string) => api.post(`/resumes/${id}/set-master`),
  // Sections
  listSections: (resumeId: string) => api.get(`/resumes/${resumeId}/sections`),
  createSection: (resumeId: string, data: any) => api.post(`/resumes/${resumeId}/sections`, data),
  updateSection: (resumeId: string, sectionId: string, data: any) =>
    api.patch(`/resumes/${resumeId}/sections/${sectionId}`, data),
  deleteSection: (resumeId: string, sectionId: string) =>
    api.delete(`/resumes/${resumeId}/sections/${sectionId}`),
};

export const jobsApi = {
  search: (params: any) => api.get('/jobs', { params }),
  get: (id: string) => api.get(`/jobs/${id}`),
  getAnalysis: (id: string) => api.get(`/jobs/${id}/analysis`),
  discover: () => api.post('/jobs/discover'),
  listSources: () => api.get('/jobs/sources'),
};

export const matchesApi = {
  list: (params?: { status?: string; min_score?: number; limit?: number }) =>
    api.get('/matches', { params }),
  get: (id: string) => api.get(`/matches/${id}`),
  generate: (data: any) => api.post('/matches/generate', data),
  review: (id: string) => api.post(`/matches/${id}/review`),
  dismiss: (id: string) => api.delete(`/matches/${id}`),
};

export const shortlistApi = {
  list: () => api.get('/shortlist'),
  add: (data: { job_id: string; priority?: number; notes?: string }) => api.post('/shortlist', data),
  update: (id: string, data: any) => api.patch(`/shortlist/${id}`, data),
  remove: (id: string) => api.delete(`/shortlist/${id}`),
};

export const applicationsApi = {
  list: (status?: string) => api.get('/applications', { params: { status_filter: status } }),
  create: (data: any) => api.post('/applications', data),
  get: (id: string) => api.get(`/applications/${id}`),
  update: (id: string, data: any) => api.patch(`/applications/${id}`, data),
  delete: (id: string) => api.delete(`/applications/${id}`),
  submit: (id: string) => api.post(`/applications/${id}/submit`),
  approve: (id: string) => api.post(`/applications/${id}/approve`),
  getTimeline: (id: string) => api.get(`/applications/${id}/timeline`),
};

export const analyticsApi = {
  overview: () => api.get('/analytics/overview'),
  jobsDiscovered: (days?: number) => api.get('/analytics/jobs-discovered', { params: { days } }),
  matchDistribution: () => api.get('/analytics/match-distribution'),
  applicationFunnel: () => api.get('/analytics/application-funnel'),
  skillsDemand: (limit?: number) => api.get('/analytics/skills-demand', { params: { limit } }),
  sourceEffectiveness: () => api.get('/analytics/source-effectiveness'),
  dashboard: () => api.get('/analytics/dashboard'),
};

export const notificationsApi = {
  list: (params?: { page?: number; page_size?: number; unread_only?: boolean }) =>
    api.get('/notifications', { params }),
  unreadCount: () => api.get('/notifications/unread-count'),
  markRead: (id: string) => api.patch(`/notifications/${id}/read`),
  markMultipleRead: (ids: string[]) => api.post('/notifications/mark-read', { notification_ids: ids }),
  markAllRead: () => api.post('/notifications/mark-all-read'),
};