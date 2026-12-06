export type EntryType = "expense" | "income";

export const CURRENCIES = ["EUR", "USD", "GBP", "JPY", "CNY"] as const;
export type CurrencyCode = (typeof CURRENCIES)[number];

const EXPONENTS: Record<string, number> = {
  EUR: 2,
  USD: 2,
  GBP: 2,
  JPY: 0,
  CNY: 2,
};

export interface CategoryTotal {
  category: string;
  amount_cents: number;
}

export interface CurrencyBalance {
  currency: string;
  income_cents: number;
  expense_cents: number;
  net_cents: number;
  expense_by_category: CategoryTotal[];
  income_by_category: CategoryTotal[];
}

export interface Balance {
  start: string;
  end: string;
  currencies: CurrencyBalance[];
}

export interface LedgerEntry {
  id: string;
  type: EntryType;
  amount_cents: number;
  currency: string;
  payee: string;
  notes: string;
  category: string;
  payment_method: string;
  occurred_at: string;
  created_at: string;
  updated_at: string;
  source_rule_id?: string | null;
}

export interface RecurringRule {
  id: string;
  type: EntryType;
  amount_cents: number;
  currency: string;
  payee: string;
  notes: string;
  category: string;
  day_of_month: number;
  enabled: boolean;
  created_on: string;
  next_due: string;
}

export interface EntryPage {
  items: LedgerEntry[];
  next_cursor: string | null;
}

export interface MonthExpenseBucket {
  month: string;
  expense_cents: number;
  income_cents: number;
  net_cents: number;
  expense_by_category: CategoryTotal[];
}

export interface CurrencyExpenseYear {
  currency: string;
  expense_cents: number;
  income_cents: number;
  net_cents: number;
  expense_by_category: CategoryTotal[];
  months: MonthExpenseBucket[];
}

export interface ExpenseYear {
  year: number;
  start: string;
  end: string;
  currencies: CurrencyExpenseYear[];
}

export const MONTH_TICKS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"] as const;

export const UNCATEGORIZED_FILL = "bg-[#B0B0B0]" as const;

export const STACK_FILLS = [
  "bg-[#111111]",
  "bg-[#2563EB]",
  "bg-[#E11D48]",
  "bg-[#059669]",
  "bg-[#D97706]",
  "bg-[#7C3AED]",
  "bg-[#0891B2]",
  "bg-[#EA580C]",
  "bg-[#4F46E5]",
  "bg-[#65A30D]",
] as const;

export function amountInputFromCents(cents: number, currency = "EUR"): string {
  const exponent = EXPONENTS[currency] ?? 2;
  if (exponent === 0) {
    return String(cents);
  }
  const factor = 10 ** exponent;
  const whole = Math.trunc(cents / factor);
  const rest = String(Math.abs(cents) % factor).padStart(exponent, "0");
  return `${whole},${rest}`;
}

export function formatCents(cents: number, currency = "EUR"): string {
  const sign = cents < 0 ? "-" : "";
  const abs = Math.abs(cents);
  const exponent = EXPONENTS[currency] ?? 2;
  if (exponent === 0) {
    return `${sign}${abs} ${currency}`;
  }
  return `${sign}${amountInputFromCents(abs, currency)} ${currency}`;
}

export function monthLabel(start: string): string {
  if (!start) {
    return "";
  }
  const [year, month] = start.split("-");
  const date = new Date(Date.UTC(Number(year), Number(month) - 1, 1));
  return date.toLocaleString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" });
}

export function madridYear(at: Date = new Date()): string {
  return madridYearMonth(at).slice(0, 4);
}

export function categoryFillClass(category: string, names: string[]): string {
  if (category === "Uncategorized") {
    return UNCATEGORIZED_FILL;
  }
  const others = names.filter((name) => name !== "Uncategorized");
  const index = Math.max(0, others.indexOf(category));
  return STACK_FILLS[index % STACK_FILLS.length] ?? "bg-[#111111]";
}

export function sharePercent(amount: number, total: number): string {
  if (total <= 0) {
    return "0%";
  }
  return `${Math.round((amount / total) * 100)}%`;
}

export function parseYearMonth(raw: string | null | undefined): string | null {
  if (!raw || !/^\d{4}-\d{2}$/.test(raw)) {
    return null;
  }
  const month = Number(raw.slice(5, 7));
  if (month < 1 || month > 12) {
    return null;
  }
  return raw;
}

export function yearBounds(year: string): { start: string; end: string } {
  return { start: `${year}-01-01`, end: `${year}-12-31` };
}

export function occupiedYears(months: string[]): string[] {
  const years = new Set<string>();
  for (const month of months) {
    years.add(month.slice(0, 4));
  }
  return [...years].sort();
}

export function madridDate(at: Date = new Date()): string {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Madrid",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(at);
  const year = parts.find((part) => part.type === "year")?.value ?? "";
  const month = parts.find((part) => part.type === "month")?.value ?? "";
  const day = parts.find((part) => part.type === "day")?.value ?? "";
  return `${year}-${month}-${day}`;
}

export function defaultOccurrenceOn(selectedMonth: string, at: Date = new Date()): string {
  if (selectedMonth === madridYearMonth(at)) {
    return madridDate(at);
  }
  const year = selectedMonth.slice(0, 4);
  const month = selectedMonth.slice(5, 7);
  return `${year}-${month}-01`;
}

export function madridYearMonth(at: Date = new Date()): string {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Madrid",
    year: "numeric",
    month: "2-digit",
  }).formatToParts(at);
  const year = parts.find((part) => part.type === "year")?.value ?? "";
  const month = parts.find((part) => part.type === "month")?.value ?? "";
  return `${year}-${month}`;
}

function yearMonthParts(yearMonth: string): { year: number; month: number } {
  return { year: Number(yearMonth.slice(0, 4)), month: Number(yearMonth.slice(5, 7)) };
}

export function monthBounds(yearMonth: string): { start: string; end: string } {
  const { year, month } = yearMonthParts(yearMonth);
  const last = new Date(Date.UTC(year, month, 0)).getUTCDate();
  const pad = (value: number) => String(value).padStart(2, "0");
  return { start: `${year}-${pad(month)}-01`, end: `${year}-${pad(month)}-${pad(last)}` };
}

export function formatOccurrenceDate(iso: string): string {
  const calendar = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (calendar) {
    const year = Number(calendar[1]);
    const month = Number(calendar[2]);
    const day = Number(calendar[3]);
    return formatOccurrenceDate(new Date(Date.UTC(year, month - 1, day, 12)).toISOString());
  }
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Europe/Madrid",
    day: "numeric",
    month: "short",
    year: "numeric",
  }).formatToParts(new Date(iso));
  const day = parts.find((part) => part.type === "day")?.value ?? "";
  const month = (parts.find((part) => part.type === "month")?.value ?? "").replace(/\./g, "").toUpperCase();
  const year = parts.find((part) => part.type === "year")?.value ?? "";
  return `${day} ${month} ${year}`;
}

export function madridCalendarDay(iso: string): string {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Europe/Madrid",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date(iso));
  const year = parts.find((part) => part.type === "year")?.value ?? "";
  const month = parts.find((part) => part.type === "month")?.value ?? "";
  const day = parts.find((part) => part.type === "day")?.value ?? "";
  return `${year}-${month}-${day}`;
}

export function shiftMonth(yearMonth: string, delta: number): string {
  const { year, month } = yearMonthParts(yearMonth);
  const date = new Date(Date.UTC(year, month - 1 + delta, 1));
  return `${date.getUTCFullYear()}-${String(date.getUTCMonth() + 1).padStart(2, "0")}`;
}
