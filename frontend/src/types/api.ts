// API Response Types

export interface Token {
  access_token: string;
  token_type: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  created_at: string;
}

export interface AuthResponse {
  user: UserResponse;
  tokens: TokenPair;
}

// Candidate Types
export interface CandidateBase {
  email: string;
  full_name: string;
  headline?: string;
  location?: string;
  phone?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  summary?: string;
  visa_status?: string;
  notice_period_days?: number;
  salary_expectation_min?: number;
  salary_expectation_max?: number;
  salary_currency: string;
  preferred_locations: string[];
  preferred_employment_types: string[];
  remote_preference?: string;
}

export interface CandidateResponse extends CandidateBase {
  id: string;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateSkillBase {
  skill_name: string;
  proficiency: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  category?: string;
  years_experience?: number;
  is_verified: boolean;
  source?: string;
  evidence?: Record<string, any>;
}

export interface CandidateSkillResponse extends CandidateSkillBase {
  id: string;
  candidate_id: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateExperienceBase {
  company: string;
  title: string;
  location?: string;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  description?: string;
  achievements?: string[];
  technologies: string[];
  employment_type?: string;
  company_url?: string;
  display_order: number;
}

export interface CandidateExperienceResponse extends CandidateExperienceBase {
  id: string;
  candidate_id: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateEducationBase {
  institution: string;
  degree: string;
  field_of_study?: string;
  location?: string;
  start_date?: string;
  end_date?: string;
  grade?: string;
  activities?: string;
  display_order: number;
}

export interface CandidateEducationResponse extends CandidateEducationBase {
  id: string;
  candidate_id: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateCertificationBase {
  name: string;
  issuer: string;
  issue_date?: string;
  expiry_date?: string;
  credential_id?: string;
  credential_url?: string;
  display_order: number;
}

export interface CandidateCertificationResponse extends CandidateCertificationBase {
  id: string;
  candidate_id: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateProjectBase {
  name: string;
  description?: string;
  url?: string;
  github_url?: string;
  start_date?: string;
  end_date?: string;
  technologies: string[];
  highlights?: string[];
  display_order: number;
}

export interface CandidateProjectResponse extends CandidateProjectBase {
  id: string;
  candidate_id: string;
  created_at: string;
  updated_at: string;
}

// Resume Types
export interface ResumeBase {
  title: string;
  is_master: boolean;
  content: Record<string, any>;
  version: number;
}

export interface ResumeResponse extends ResumeBase {
  id: string;
  candidate_id: string;
  latex_source?: string;
  pdf_url?: string;
  ats_score?: number;
  created_at: string;
  updated_at: string;
}

export interface ResumeSectionBase {
  section_type: 'summary' | 'experience' | 'education' | 'skills' | 'projects' | 'certifications' | 'custom';
  content: Record<string, any>;
  display_order: number;
  is_visible: boolean;
}

export interface ResumeSectionResponse extends ResumeSectionBase {
  id: string;
  resume_id: string;
  created_at: string;
  updated_at: string;
}

export interface ResumeWithSections extends ResumeResponse {
  sections: ResumeSectionResponse[];
}

// Job Types
export interface JobBase {
  source: 'linkedin' | 'indeed' | 'company_api' | 'manual';
  source_url: string;
  source_job_id?: string;
  title: string;
  company: string;
  location?: string;
  description?: string;
  description_html?: string;
  posted_date?: string;
  expires_at?: string;
  is_active: boolean;
  employment_type?: string;
  experience_level?: string;
  salary_min?: number;
  salary_max?: number;
  salary_currency?: string;
  remote_policy?: 'remote' | 'hybrid' | 'onsite' | 'flexible';
  visa_sponsorship?: boolean;
  application_url?: string;
  company_logo_url?: string;
  company_size?: string;
  industry?: string;
}

export interface JobResponse extends JobBase {
  id: string;
  scraped_at: string;
  created_at: string;
  updated_at: string;
}

export interface JobSearchParams {
  query?: string;
  source?: string;
  location?: string;
  company?: string;
  employment_type?: string;
  experience_level?: string;
  remote_policy?: string;
  visa_sponsorship?: boolean;
  salary_min?: number;
  salary_max?: number;
  posted_after?: string;
  posted_before?: string;
  page: number;
  page_size: number;
  sort_by: 'posted_date' | 'scraped_at' | 'title' | 'company';
  sort_order: 'asc' | 'desc';
}

export interface JobSearchResponse {
  jobs: JobResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// Job Analysis
export interface JobAnalysisResponse {
  id: string;
  job_id: string;
  title?: string;
  company?: string;
  location?: string;
  employment_type?: string;
  experience_level?: string;
  salary_min?: number;
  salary_max?: number;
  salary_currency?: string;
  remote_policy?: string;
  visa_sponsorship?: boolean;
  required_skills?: Array<{ name: string; importance: number; evidence?: string }>;
  preferred_skills?: Array<{ name: string; importance: number }>;
  nice_to_have_skills?: Array<{ name: string }>;
  responsibilities?: string[];
  benefits?: string[];
  culture_signals?: Record<string, any>;
  keywords: string[];
  model_version?: string;
  confidence_score?: number;
  analyzed_at: string;
}

// Job Match
export interface MatchDetails {
  skill_match: number;
  experience_match: number;
  location_match: number;
  salary_match: number;
  culture_match: number;
  explanation: string;
}

export interface JobMatchResponse {
  id: string;
  job_id: string;
  candidate_id: string;
  match_score: number;
  match_details: MatchDetails;
  skill_gaps?: Record<string, any>;
  strengths?: Record<string, any>;
  status: 'new' | 'reviewed' | 'shortlisted' | 'applied' | 'rejected' | 'archived';
  created_at: string;
  reviewed_at?: string;
}

export interface MatchRequest {
  candidate_id: string;
  job_ids?: string[];
  min_score: number;
  limit: number;
}

export interface MatchResponse {
  matches_created: number;
  matches: JobMatchResponse[];
}

// Shortlist
export interface ShortlistResponse {
  id: string;
  candidate_id: string;
  job_id: string;
  match_score?: number;
  priority: number;
  notes?: string;
  added_at: string;
  reviewed_at?: string;
  removed_at?: string;
  removal_reason?: string;
  job?: JobResponse;
}

export interface ShortlistWithJob extends ShortlistResponse {
  job: JobResponse;
}

// Application
export interface ApplicationBase {
  cover_letter?: string;
  status: 'draft' | 'pending_approval' | 'approved' | 'submitting' | 'submitted' | 'under_review' | 'interview_scheduled' | 'interview_completed' | 'offer_received' | 'offer_accepted' | 'offer_declined' | 'rejected' | 'withdrawn' | 'archived';
  source?: 'manual' | 'linkedin_easy_apply' | 'company_portal' | 'email' | 'api';
  external_id?: string;
  external_status?: string;
  metadata?: Record<string, any>;
}

export interface ApplicationResponse extends ApplicationBase {
  id: string;
  candidate_id: string;
  job_id: string;
  resume_id: string;
  submitted_at?: string;
  created_at: string;
  updated_at: string;
}

export interface ApplicationTimelineResponse {
  id: string;
  application_id: string;
  status: string;
  notes?: string;
  changed_by?: string;
  metadata?: Record<string, any>;
  created_at: string;
}

export interface ApplicationWithDetails extends ApplicationResponse {
  job?: JobResponse;
  resume?: ResumeResponse;
  timeline: ApplicationTimelineResponse[];
}

// Analytics
export interface AnalyticsOverview {
  total_jobs_discovered: number;
  total_matches: number;
  avg_match_score: number;
  shortlisted_jobs: number;
  active_applications: number;
  interviews_scheduled: number;
  offers_received: number;
  jobs_this_week: number;
  matches_this_week: number;
  applications_this_week: number;
}

export interface JobsDiscoveredStats {
  date: string;
  count: number;
  sources: Record<string, number>;
}

export interface MatchDistribution {
  range: string;
  count: number;
}

export interface ApplicationFunnel {
  stage: string;
  count: number;
  percentage: number;
}

export interface SkillsDemand {
  skill: string;
  count: number;
  avg_importance: number;
}

export interface SourceEffectiveness {
  source: string;
  jobs_found: number;
  matches_generated: number;
  applications_submitted: number;
  conversion_rate: number;
}

export interface AnalyticsDashboard {
  overview: AnalyticsOverview;
  jobs_discovered: JobsDiscoveredStats[];
  match_distribution: MatchDistribution[];
  application_funnel: ApplicationFunnel[];
  skills_demand: SkillsDemand[];
  source_effectiveness: SourceEffectiveness[];
}

// Notifications
export interface NotificationResponse {
  id: string;
  user_id: string;
  type: 'job_match' | 'application_update' | 'deadline' | 'system' | 'error';
  title: string;
  message: string;
  data?: Record<string, any>;
  is_read: boolean;
  priority: number;
  created_at: string;
  read_at?: string;
}

export interface NotificationListResponse {
  notifications: NotificationResponse[];
  total: number;
  unread_count: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// Pagination
export interface PaginationParams {
  page: number;
  page_size: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}