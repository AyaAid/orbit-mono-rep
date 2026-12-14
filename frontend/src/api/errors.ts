import type { FieldErrors, InstanceField } from '../types/instance';

interface ValidationDetail {
  loc: (string | number)[];
  msg: string;
}

const FIELD_KEYWORDS: [InstanceField, RegExp][] = [
  ['repository_url', /repository|url|dépôt/i],
  ['name', /\bname\b|\bnom\b/i],
  ['port', /\bport\b/i],
];

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public fieldErrors: FieldErrors = {},
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

function readDetail(body: string): unknown {
  try {
    return (JSON.parse(body) as { detail?: unknown } | null)?.detail;
  } catch {
    return undefined;
  }
}

function isValidationDetail(entry: unknown): entry is ValidationDetail {
  const detail = entry as Partial<ValidationDetail> | null;
  return Array.isArray(detail?.loc) && typeof detail.msg === 'string';
}

function fieldErrorsFromList(details: ValidationDetail[]): FieldErrors {
  const errors: FieldErrors = {};
  for (const { loc, msg } of details) {
    const match = FIELD_KEYWORDS.find(([field]) => field === loc.at(-1));
    if (match) errors[match[0]] = msg;
  }
  return errors;
}

/** Attaches a 400 text message to the form field it mentions. */
function fieldErrorsFromText(message: string): FieldErrors {
  const match = FIELD_KEYWORDS.find(([, keyword]) => keyword.test(message));
  return match ? { [match[0]]: message } : {};
}

function isJson(body: string): boolean {
  try {
    JSON.parse(body);
    return true;
  } catch {
    return false;
  }
}

/** Returns the plain text of a response body, or the fallback if it is empty, HTML or JSON. */
function readText(body: string, fallbackMessage: string): string {
  const text = body.trim();
  return text && !text.startsWith('<') && !isJson(text) ? text : fallbackMessage;
}

export function toApiError(status: number, body: string, statusText: string): ApiError {
  const detail = readDetail(body);
  const fallbackMessage = statusText || `HTTP ${status}`;
  if (Array.isArray(detail)) {
    const details = detail.filter(isValidationDetail);
    const message = details.map(({ msg }) => msg).join(', ') || fallbackMessage;
    return new ApiError(status, message, fieldErrorsFromList(details));
  }
  if (typeof detail === 'string') {
    return new ApiError(status, detail, status === 400 ? fieldErrorsFromText(detail) : {});
  }
  return new ApiError(status, readText(body, fallbackMessage));
}
