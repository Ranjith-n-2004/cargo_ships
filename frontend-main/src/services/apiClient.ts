import { ApiErrorKind } from '../types/fleet';

export interface ApiResult<T> {
  ok: boolean;
  data: T | null;
  status: number;
  error: string | null;
  errorKind: ApiErrorKind | null;
}

export interface ApiRequestOptions {
  responseType?: 'pdf';
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  body?: unknown;
  timeoutMs?: number;
  headers?: Record<string, string>;
  signal?: AbortSignal;
}

const STORAGE_URL_KEY = 'gfms_api_base_url';
const STORAGE_TOKEN_KEY = 'gfms_auth_token';
const STORAGE_TIMEOUT_KEY = 'gfms_api_timeout_ms';

const DEFAULT_TIMEOUT_MS = 10000;

function getEnvBaseUrl(): string {
  try {
    const env = (import.meta as unknown as { env?: Record<string, string | undefined> }).env;
    return (env?.VITE_API_BASE_URL || '').trim().replace(/\/+$/, '');
  } catch {
    return '';
  }
}

class ApiClient {
  private baseUrl: string;
  private authToken: string | null;
  private timeoutMs: number;
  private renewal: Promise<string | null> | null = null;

  private sessionId(token: string): string | undefined {
    try {
      return JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).sid;
    } catch {
      return undefined;
    }
  }

  private async renew(token: string): Promise<string | null> {
    // The server verifies the cookie. The tab identifier prevents cross-account retries.
    const base = this.baseUrl;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      const sid = this.sessionId(token);
      if (!sid) return null;
      const response = await fetch(base + '/auth/refresh/', {
        method: 'POST', credentials: 'include', signal: controller.signal,
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sid }),
      });
      if (!response.ok) return null;
      const data = await response.json();
      if (this.baseUrl !== base || this.authToken !== token || !data.token) return null;
      this.setAuthToken(data.token, window.localStorage.getItem(STORAGE_TOKEN_KEY) === token);
      return data.token;
    } catch {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  constructor() {
    this.baseUrl = this.readStoredBaseUrl();
    this.authToken = this.readStoredToken();
    this.timeoutMs = this.readStoredTimeout();
  }

  private readStoredBaseUrl(): string {
    if (typeof window !== 'undefined') {
      const saved = window.localStorage.getItem(STORAGE_URL_KEY);
      if (saved?.trim()) {
        return saved.trim().replace(/\/+$/, '');
      }
    }
    return getEnvBaseUrl();
  }

  private readStoredToken(): string | null {
    if (typeof window !== 'undefined') {
      return window.localStorage.getItem(STORAGE_TOKEN_KEY) || window.sessionStorage.getItem(STORAGE_TOKEN_KEY);
    }
    return null;
  }

  private readStoredTimeout(): number {
    if (typeof window !== 'undefined') {
      const raw = window.localStorage.getItem(STORAGE_TIMEOUT_KEY);
      const parsed = raw ? Number(raw) : NaN;
      if (!Number.isNaN(parsed) && parsed >= 1000 && parsed <= 120000) {
        return parsed;
      }
    }
    return DEFAULT_TIMEOUT_MS;
  }

  public getBaseUrl(): string {
    return this.baseUrl;
  }

  public setBaseUrl(url: string): void {
    const normalized = url.trim().replace(/\/+$/, '');
    this.baseUrl = normalized;
    if (typeof window !== 'undefined') {
      window.localStorage.setItem(STORAGE_URL_KEY, normalized);
    }
  }

  public getTimeoutMs(): number {
    return this.timeoutMs;
  }

  public setTimeoutMs(ms: number): void {
    const clamped = Math.max(1000, Math.min(120000, Math.round(ms)));
    this.timeoutMs = clamped;
    if (typeof window !== 'undefined') {
      window.localStorage.setItem(STORAGE_TIMEOUT_KEY, String(clamped));
    }
  }

  public getAuthToken(): string | null {
    return this.authToken;
  }

  public setAuthToken(token: string | null, remember = false): void {
    this.authToken = token;
    if (typeof window !== 'undefined') {
      window.localStorage.removeItem(STORAGE_TOKEN_KEY);
      window.sessionStorage.removeItem(STORAGE_TOKEN_KEY);
      if (token) {
        if (remember) {
          window.localStorage.setItem(STORAGE_TOKEN_KEY, token);
        } else {
          window.sessionStorage.setItem(STORAGE_TOKEN_KEY, token);
        }
      }
    }
  }

  public isConfigured(): boolean {
    return this.baseUrl.length > 0;
  }

  public async request<T>(endpoint: string, options: ApiRequestOptions = {}): Promise<ApiResult<T>> {
    if (!this.baseUrl) {
      return {
        ok: false,
        data: null,
        status: 0,
        error: 'Green Fleet is temporarily unavailable. Please try again later.',
        errorKind: 'not_configured',
      };
    }

    const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
    const url = `${this.baseUrl}${cleanEndpoint}`;
    const timeout = options.timeoutMs ?? this.timeoutMs;
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    if (options.signal) {
      options.signal.addEventListener('abort', () => controller.abort(), { once: true });
    }

    const login = cleanEndpoint === '/auth/login/' || cleanEndpoint === '/auth/register/';
    const logout = cleanEndpoint === '/auth/logout/';
    const token = login || logout ? null : this.authToken;
    const body = logout ? { sid: this.sessionId(this.authToken || '') } : options.body;
    const headers: Record<string, string> = {
      Accept: options.responseType === 'pdf' ? 'application/pdf, application/json' : 'application/json',
      ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    };

    try {
      const send = () => fetch(url, {
        credentials: cleanEndpoint.startsWith('/auth/') ? 'include' : 'same-origin',
        method: options.method || 'GET',
        headers,
        body: body !== undefined ? JSON.stringify(body) : undefined,
        signal: controller.signal,
      });

      let response = await send();
      if (response.status === 401 && token && !controller.signal.aborted) {
        if (this.authToken === token) {
          this.renewal ??= this.renew(token).finally(() => { this.renewal = null; });
          await this.renewal;
        }
        const next = this.authToken;
        if (next && next !== token && url === this.baseUrl + cleanEndpoint &&
            this.sessionId(next) && this.sessionId(next) === this.sessionId(token)) {
          headers.Authorization = 'Bearer ' + next;
          response = await send();
        }
      }
      clearTimeout(timeoutId);

      if (response.status === 401 || response.status === 403) {
        return {
          ok: false,
          data: null,
          status: response.status,
          error: 'Please sign in again to continue.',
          errorKind: 'unauthorized',
        };
      }

      if (response.status === 204) {
        return {
          ok: true,
          data: null,
          status: 204,
          error: null,
          errorKind: null,
        };
      }

      const contentType = response.headers.get('content-type') || '';
      if (options.responseType === 'pdf' && response.ok && contentType.includes('application/pdf')) {
        return { ok: true, data: await response.blob() as T, status: response.status, error: null, errorKind: null };
      }
      if (!contentType.includes('application/json')) {
        return {
          ok: false,
          data: null,
          status: response.status,
          error: 'Unable to load the results. Please try again.',
          errorKind: 'invalid_response',
        };
      }

      let parsed: unknown;
      try {
        parsed = await response.json();
      } catch {
        return {
          ok: false,
          data: null,
          status: response.status,
          error: 'Unable to read the results. Please try again.',
          errorKind: 'invalid_response',
        };
      }

      if (!response.ok) {
        const message = response.status >= 500
          ? 'Green Fleet is temporarily unavailable. Please try again later.'
          : extractErrorMessage(parsed) || 'Unable to complete your request. Please try again.';
        return {
          ok: false,
          data: null,
          status: response.status,
          error: message,
          errorKind: response.status >= 500 ? 'server' : 'validation',
        };
      }

      return {
        ok: true,
        data: parsed as T,
        status: response.status,
        error: null,
        errorKind: null,
      };
    } catch (err) {
      clearTimeout(timeoutId);
      if (err instanceof DOMException && err.name === 'AbortError') {
        return {
          ok: false,
          data: null,
          status: 0,
          error: 'This is taking longer than expected. Please try again.',
          errorKind: 'timeout',
        };
      }
      return {
        ok: false,
        data: null,
        status: 0,
        error: 'Unable to connect. Check your connection and try again.',
        errorKind: 'network',
      };
    }
  }
}

function extractErrorMessage(payload: unknown): string | null {
  if (!payload || typeof payload !== 'object') return null;
  const record = payload as Record<string, unknown>;
  if (typeof record.message === 'string') return record.message;
  if (typeof record.error === 'string') return record.error;

  const detail = typeof record.detail === 'string' ? record.detail : null;
  if (detail && detail !== 'Validation failed.') return detail;

  const validationErrors = record.errors ?? record;
  const messages = collectValidationMessages(validationErrors);
  if (messages.length > 0) return messages.join(' ');
  return detail;
}

function collectValidationMessages(errors: unknown, field = ''): string[] {
  if (Array.isArray(errors)) {
    return errors.flatMap((message) => {
      if (typeof message !== 'string') return [];
      return [field ? `${field}: ${message}` : message];
    });
  }
  if (!errors || typeof errors !== 'object') return [];

  return Object.entries(errors as Record<string, unknown>).flatMap(([key, value]) => {
    const path = field ? `${field}.${key}` : key;
    return collectValidationMessages(value, path);
  });
}

export const apiClient = new ApiClient();
export { ApiClient };
