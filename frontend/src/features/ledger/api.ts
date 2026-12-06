import type { Balance, EntryPage, EntryType, ExpenseYear, LedgerEntry, RecurringRule } from "./types";

export function resolveApiBase(value: string | undefined): string {
  return value?.trim() ?? "";
}

const base = () => resolveApiBase(import.meta.env.VITE_API_BASE_URL);

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${base()}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });
  if (response.status === 204) {
    return undefined as T;
  }
  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || response.statusText);
  }
  return (await response.json()) as T;
}

export function fetchBalance(start?: string, end?: string): Promise<Balance> {
  const params = new URLSearchParams();
  if (start) {
    params.set("start", start);
  }
  if (end) {
    params.set("end", end);
  }
  const query = params.toString();
  return request<Balance>(`/api/v1/balance${query ? `?${query}` : ""}`);
}

export function fetchEntries(
  cursor?: string | null,
  limit = 8,
  start?: string,
  end?: string,
  category?: string,
  payee?: string,
): Promise<EntryPage> {
  const params = new URLSearchParams({ limit: String(limit) });
  if (cursor) {
    params.set("cursor", cursor);
  }
  if (start) {
    params.set("start", start);
  }
  if (end) {
    params.set("end", end);
  }
  if (category) {
    params.set("category", category);
  }
  if (payee) {
    params.set("payee", payee);
  }
  return request<EntryPage>(`/api/v1/entries?${params.toString()}`);
}

export function fetchEntryMonths(): Promise<{ months: string[] }> {
  return request<{ months: string[] }>("/api/v1/entry-months");
}

export function fetchExpenseYear(year: string): Promise<ExpenseYear> {
  return request<ExpenseYear>(`/api/v1/expense-year?year=${year}`);
}

export function fetchCategories(type: EntryType): Promise<{ type: string; categories: string[] }> {
  return request(`/api/v1/categories?type=${type}`);
}

export function createEntry(body: {
  type: EntryType;
  amount: string;
  payee: string;
  category?: string;
  currency?: string;
  notes?: string;
  occurred_at?: string;
}): Promise<LedgerEntry> {
  return request<LedgerEntry>("/api/v1/entries", { method: "POST", body: JSON.stringify(body) });
}

export function patchEntry(
  id: string,
  body: { category: string; payee: string; notes: string },
): Promise<LedgerEntry> {
  return request<LedgerEntry>(`/api/v1/entries/${id}`, {
    method: "PATCH",
    body: JSON.stringify(body),
  });
}

export function deleteEntry(id: string): Promise<void> {
  return request<void>(`/api/v1/entries/${id}`, { method: "DELETE" });
}

export function fetchRecurring(): Promise<RecurringRule[]> {
  return request<RecurringRule[]>("/api/v1/recurring");
}

export function createRecurring(body: {
  type: EntryType;
  amount: string;
  payee: string;
  day_of_month: number;
  category?: string;
  currency?: string;
  notes?: string;
  enabled?: boolean;
}): Promise<RecurringRule> {
  return request<RecurringRule>("/api/v1/recurring", { method: "POST", body: JSON.stringify(body) });
}

export function patchRecurring(
  id: string,
  body: {
    amount?: string;
    currency?: string;
    payee?: string;
    category?: string;
    notes?: string;
    day_of_month?: number;
    enabled?: boolean;
  },
): Promise<RecurringRule> {
  return request<RecurringRule>(`/api/v1/recurring/${id}`, {
    method: "PATCH",
    body: JSON.stringify(body),
  });
}

export function deleteRecurring(id: string): Promise<void> {
  return request<void>(`/api/v1/recurring/${id}`, { method: "DELETE" });
}
