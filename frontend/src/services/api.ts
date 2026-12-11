import type {
  AqiResponse,
  CrimeResponse,
  FutureInfrastructureLocalityEndpointResponse,
  FutureInfrastructureRegistryResponse,
  FutureInfrastructureResponse,
  GeographicUncertaintySummary,
  GreenCoverResponse,
  HealthResponse,
  HealthcareResponse,
  LocalityComparisonResponse,
  LocalityDetailResponse,
  LocalityListResponse,
  LocalityOverviewResponse,
  LocalityScoreResult,
  PropertyPricesResponse,
  SchoolsResponse,
  ScoringMethodologyResponse,
  SensitivitySuiteReport,
  SourcesResponse,
  TransitResponse,
} from '../types/api';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';

const CACHE_TTL_MS = 60_000;
const MAX_CACHE_ENTRIES = 60;

interface CacheEntry {
  expiresAt: number;
  value: unknown;
}

const responseCache = new Map<string, CacheEntry>();

export function clearApiCache(): void {
  responseCache.clear();
}

export class ApiError extends Error {
  statusCode: number;
  errorCode?: string;

  constructor(statusCode: number, message: string, errorCode?: string, options?: ErrorOptions) {
    super(message, options);
    this.statusCode = statusCode;
    this.errorCode = errorCode;
    this.name = 'ApiError';
  }
}

async function parseErrorPayload(
  response: Response,
): Promise<{ message: string; code?: string }> {
  try {
    const body = (await response.json()) as {
      error?: { code?: string; message?: string };
      detail?: string;
    };
    if (body?.error?.message) {
      return { message: body.error.message, code: body.error.code };
    }
    if (typeof body?.detail === 'string') {
      return { message: body.detail };
    }
  } catch {
    // Fallback to HTTP status message below if non-JSON error body
  }
  return { message: `API request failed with HTTP ${response.status}` };
}

async function request<T>(
  endpoint: string,
  options?: RequestInit & { useCache?: boolean },
): Promise<T> {
  const { useCache = true, ...fetchOptions } = options ?? {};
  const method = (fetchOptions.method || 'GET').toUpperCase();

  if (useCache && method === 'GET') {
    const cached = responseCache.get(endpoint);
    if (cached && cached.expiresAt > Date.now()) {
      return cached.value as T;
    }
    if (cached) {
      responseCache.delete(endpoint);
    }
  }

  const url = `${API_BASE_URL}${endpoint}`;
  try {
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
      },
      ...fetchOptions,
    });

    if (!response.ok) {
      const parsed = await parseErrorPayload(response);
      throw new ApiError(response.status, parsed.message, parsed.code);
    }

    const payload = (await response.json()) as T;
    if (useCache && method === 'GET') {
      if (responseCache.size >= MAX_CACHE_ENTRIES) {
        const oldestKey = responseCache.keys().next().value;
        if (oldestKey) responseCache.delete(oldestKey);
      }
      responseCache.set(endpoint, {
        expiresAt: Date.now() + CACHE_TTL_MS,
        value: payload,
      });
    }
    return payload;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new Error('Network error: Unable to reach FastAPI backend server.', {
      cause: error,
    });
  }
}

export const apiClient = {
  getHealth: (signal?: AbortSignal) =>
    request<HealthResponse>('/health', { signal, useCache: false }),

  getLocalities: (signal?: AbortSignal) =>
    request<LocalityListResponse>('/localities', { signal }),

  getLocalityDetail: (id: string, signal?: AbortSignal) =>
    request<LocalityDetailResponse>(`/localities/${encodeURIComponent(id)}`, {
      signal,
    }),

  getLocalityOverview: (id: string, signal?: AbortSignal) =>
    request<LocalityOverviewResponse>(
      `/localities/${encodeURIComponent(id)}/overview`,
      { signal },
    ),

  getLocalityAqi: (
    id: string,
    params?: {
      pollutant?: string;
      start_date?: string;
      end_date?: string;
      limit?: number;
      offset?: number;
    },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.pollutant) qs.set('pollutant', params.pollutant);
    if (params?.start_date) qs.set('start_date', params.start_date);
    if (params?.end_date) qs.set('end_date', params.end_date);
    if (params?.limit) qs.set('limit', String(params.limit));
    if (params?.offset !== undefined) qs.set('offset', String(params.offset));
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<AqiResponse>(
      `/localities/${encodeURIComponent(id)}/aqi${suffix}`,
      { signal },
    );
  },

  getLocalitySchools: (
    id: string,
    params?: { radius_km?: number; category?: string; limit?: number; offset?: number },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.radius_km) qs.set('radius_km', String(params.radius_km));
    if (params?.category) qs.set('category', params.category);
    if (params?.limit) qs.set('limit', String(params.limit));
    if (params?.offset !== undefined) qs.set('offset', String(params.offset));
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<SchoolsResponse>(
      `/localities/${encodeURIComponent(id)}/schools${suffix}`,
      { signal },
    );
  },

  getLocalityHealthcare: (
    id: string,
    params?: { radius_km?: number; category?: string; limit?: number; offset?: number },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.radius_km) qs.set('radius_km', String(params.radius_km));
    if (params?.category) qs.set('category', params.category);
    if (params?.limit) qs.set('limit', String(params.limit));
    if (params?.offset !== undefined) qs.set('offset', String(params.offset));
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<HealthcareResponse>(
      `/localities/${encodeURIComponent(id)}/healthcare${suffix}`,
      { signal },
    );
  },

  getLocalityGreenCover: (
    id: string,
    params?: { start_date?: string; end_date?: string; limit?: number; offset?: number },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.start_date) qs.set('start_date', params.start_date);
    if (params?.end_date) qs.set('end_date', params.end_date);
    if (params?.limit) qs.set('limit', String(params.limit));
    if (params?.offset !== undefined) qs.set('offset', String(params.offset));
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<GreenCoverResponse>(
      `/localities/${encodeURIComponent(id)}/green-cover${suffix}`,
      { signal },
    );
  },

  getLocalityTransit: (
    id: string,
    params?: { infrastructure_type?: string },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.infrastructure_type) {
      qs.set('infrastructure_type', params.infrastructure_type);
    }
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<TransitResponse>(
      `/localities/${encodeURIComponent(id)}/transit${suffix}`,
      { signal },
    );
  },

  getLocalityCrime: (
    id: string,
    params?: { year?: number; crime_category?: string; limit?: number; offset?: number },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.year !== undefined) qs.set('year', String(params.year));
    if (params?.crime_category) qs.set('crime_category', params.crime_category);
    if (params?.limit) qs.set('limit', String(params.limit));
    if (params?.offset !== undefined) qs.set('offset', String(params.offset));
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<CrimeResponse>(
      `/localities/${encodeURIComponent(id)}/crime${suffix}`,
      { signal },
    );
  },

  getLocalityFutureInfrastructure: (id: string, signal?: AbortSignal) =>
    request<FutureInfrastructureResponse>(
      `/localities/${encodeURIComponent(id)}/future-infrastructure`,
      { signal },
    ),

  getLocalityPropertyPrices: (id: string, signal?: AbortSignal) =>
    request<PropertyPricesResponse>(
      `/localities/${encodeURIComponent(id)}/property-prices`,
      { signal },
    ),

  getFutureInfrastructureRegistry: (
    params?: { status?: string; include_operational?: boolean },
    signal?: AbortSignal,
  ) => {
    const qs = new URLSearchParams();
    if (params?.status) qs.set('status', params.status);
    if (params?.include_operational) {
      qs.set('include_operational', String(params.include_operational));
    }
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<FutureInfrastructureRegistryResponse>(
      `/future-infrastructure${suffix}`,
      { signal },
    );
  },

  compareLocalities: (ids: string[], signal?: AbortSignal) =>
    request<LocalityComparisonResponse>(
      `/localities/compare?ids=${encodeURIComponent(ids.join(','))}`,
      { signal },
    ),

  getSources: (signal?: AbortSignal) =>
    request<SourcesResponse>('/sources', { signal }),

  getAllCurrentScores: (signal?: AbortSignal) =>
    request<LocalityScoreResult[]>('/scores/current', { signal }),

  getLocalityCurrentScore: (id: string, signal?: AbortSignal) =>
    request<LocalityScoreResult>(
      `/scores/current-quality/${encodeURIComponent(id)}`,
      { signal },
    ),

  getFutureInfrastructureAssessment: (id: string, signal?: AbortSignal) =>
    request<FutureInfrastructureLocalityEndpointResponse>(
      `/scores/future-infrastructure/${encodeURIComponent(id)}`,
      { signal },
    ),

  getScoringMethodology: (signal?: AbortSignal) =>
    request<ScoringMethodologyResponse>('/scoring/methodology', { signal }),

  getSensitivityAnalysis: (signal?: AbortSignal) =>
    request<SensitivitySuiteReport>('/scores/sensitivity', { signal }),

  getGeographicUncertainty: (signal?: AbortSignal) =>
    request<GeographicUncertaintySummary[]>('/scores/geographic-uncertainty', {
      signal,
    }),

  getChangelog: (signal?: AbortSignal) =>
    request<{
      count: number;
      entries: Array<{
        version_id: string;
        published_date: string;
        change_description: string;
        affected_scope: string;
        source_or_methodology_change: string;
        reason: string;
      }>;
    }>('/changelog', { signal }),

  getIssues: (signal?: AbortSignal) =>
    request<{
      count: number;
      issues: Array<{
        issue_code: string;
        reported_at: string;
        affected_target: string;
        issue_category: string;
        description: string;
        status: string;
        resolution_note: string | null;
      }>;
    }>('/issues', { signal, useCache: false }),

  createIssue: (payload: {
    affected_target: string;
    issue_category: string;
    description: string;
    optional_contact?: string;
  }) =>
    request<{
      issue_code: string;
      reported_at: string;
      affected_target: string;
      issue_category: string;
      status: string;
      privacy_note: string;
    }>('/issues', {
      method: 'POST',
      body: JSON.stringify(payload),
      useCache: false,
    }),
};

export const apiService = apiClient;
