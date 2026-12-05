import { VueQueryPlugin, QueryClient } from "@tanstack/vue-query";
import { flushPromises, mount } from "@vue/test-utils";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";

import * as api from "./api";
import HomePage from "./HomePage.vue";
import YearPage from "./YearPage.vue";
import { UNCATEGORIZED_FILL, type ExpenseYear } from "./types";

vi.mock("./api", () => ({
  fetchBalance: vi.fn(),
  fetchEntries: vi.fn(),
  fetchEntryMonths: vi.fn(),
  fetchCategories: vi.fn(),
  createEntry: vi.fn(),
  patchEntry: vi.fn(),
  deleteEntry: vi.fn(),
  fetchExpenseYear: vi.fn(),
}));

const emptyYear: ExpenseYear = { year: 2026, start: "2026-01-01", end: "2026-12-31", currencies: [] };

function monthBuckets(overrides: Record<string, { cents: number; category: string }>): ExpenseYear["currencies"][0]["months"] {
  return Array.from({ length: 12 }, (_, index) => {
    const month = `2026-${String(index + 1).padStart(2, "0")}`;
    const hit = overrides[month];
    if (!hit) {
      return { month, expense_cents: 0, expense_by_category: [] };
    }
    return {
      month,
      expense_cents: hit.cents,
      expense_by_category: [{ category: hit.category, amount_cents: hit.cents }],
    };
  });
}

async function mountYear() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/", component: HomePage },
      { path: "/year", component: YearPage },
    ],
  });
  await router.push("/year");
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(YearPage, {
    global: {
      plugins: [router, [VueQueryPlugin, { queryClient }]],
    },
  });
}

describe("YearPage", () => {
  beforeEach(() => {
    vi.useFakeTimers({ now: new Date("2026-12-05T12:00:00Z") });
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: [] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue(emptyYear);
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-12-01",
      end: "2026-12-31",
      currencies: [],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [], next_cursor: null });
    vi.mocked(api.fetchCategories).mockResolvedValue({ type: "expense", categories: ["Groceries"] });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("defaults to the current Madrid year and shows no data", async () => {
    const wrapper = await mountYear();
    await flushPromises();
    expect(api.fetchExpenseYear).toHaveBeenCalledWith("2026");
    expect(wrapper.get('[data-testid="year-label"]').text()).toBe("2026");
    expect(wrapper.get('[data-testid="no-data"]').text()).toContain("No hay datos");
    expect(wrapper.get('[data-testid="nav-year"]').classes()).toContain("text-black");
    expect(wrapper.get('[data-testid="nav-home"]').classes()).toContain("text-black/45");
    expect(wrapper.find('[data-testid="add-expense"]').exists()).toBe(false);
  });

  it("charts stacked months and a year summary", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03", "2026-04", "2025-12"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1500,
          expense_by_category: [
            { category: "Groceries", amount_cents: 1000 },
            { category: "Transport", amount_cents: 500 },
          ],
          months: monthBuckets({
            "2026-03": { cents: 1000, category: "Groceries" },
            "2026-04": { cents: 500, category: "Transport" },
          }).map((bucket) => {
            if (bucket.month === "2026-03") {
              return {
                month: "2026-03",
                expense_cents: 1500,
                expense_by_category: [
                  { category: "Groceries", amount_cents: 1000 },
                  { category: "Transport", amount_cents: 500 },
                ],
              };
            }
            return bucket;
          }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-chart"]').exists()).toBe(true);
    const legendSwatches = wrapper.findAll('[data-testid="year-legend"] span');
    expect(legendSwatches.length).toBeGreaterThanOrEqual(2);
    expect(legendSwatches[0]?.classes().join(" ")).not.toBe(legendSwatches[1]?.classes().join(" "));
    expect(wrapper.get('[data-testid="year-expense"]').text()).toContain("15,00 EUR");
    expect(wrapper.get('[data-testid="year-categories"]').text()).toContain("Groceries");
    expect(wrapper.get('[data-testid="year-range"]').text()).toContain("2026");
    expect(wrapper.get('[data-testid="prev-year"]').classes()).toContain("cursor-pointer");
    expect(wrapper.get('[data-testid="next-year"]').classes()).not.toContain("cursor-pointer");
  });

  it("paints Uncategorized gray", async () => {
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          expense_by_category: [
            { category: "Uncategorized", amount_cents: 700 },
            { category: "Transport", amount_cents: 300 },
          ],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Uncategorized" } }).map((bucket) => {
            if (bucket.month !== "2026-03") {
              return bucket;
            }
            return {
              month: "2026-03",
              expense_cents: 1000,
              expense_by_category: [
                { category: "Uncategorized", amount_cents: 700 },
                { category: "Transport", amount_cents: 300 },
              ],
            };
          }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    const uncategorized = wrapper
      .findAll('[data-testid="year-legend"] li')
      .find((row) => row.text().includes("Uncategorized"));
    expect(uncategorized?.get("span").classes()).toContain(UNCATEGORIZED_FILL);
  });
});
