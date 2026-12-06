import { VueQueryPlugin, QueryClient } from "@tanstack/vue-query";
import { flushPromises, mount } from "@vue/test-utils";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { defineComponent } from "vue";
import { createMemoryHistory, createRouter } from "vue-router";

import * as api from "./api";
import AutoPage from "./AutoPage.vue";
import FindPage from "./FindPage.vue";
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
  fetchRecurring: vi.fn(),
}));

const emptyYear: ExpenseYear = { year: 2026, start: "2026-01-01", end: "2026-12-31", currencies: [] };

function monthBuckets(
  overrides: Record<string, { cents: number; category: string; income?: number }>,
  year = 2026,
): ExpenseYear["currencies"][0]["months"] {
  return Array.from({ length: 12 }, (_, index) => {
    const month = `${year}-${String(index + 1).padStart(2, "0")}`;
    const hit = overrides[month];
    if (!hit) {
      return { month, expense_cents: 0, income_cents: 0, net_cents: 0, expense_by_category: [] };
    }
    const income = hit.income ?? 0;
    return {
      month,
      expense_cents: hit.cents,
      income_cents: income,
      net_cents: income - hit.cents,
      expense_by_category: hit.cents
        ? [{ category: hit.category, amount_cents: hit.cents }]
        : [],
    };
  });
}

const Shell = defineComponent({ template: "<RouterView />" });

function ledgerRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/", component: HomePage },
      { path: "/year", component: YearPage },
      { path: "/find", component: FindPage },
      { path: "/auto", component: AutoPage },
    ],
  });
}

async function mountYear() {
  const router = ledgerRouter();
  await router.push("/year");
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(YearPage, {
    global: {
      plugins: [router, [VueQueryPlugin, { queryClient }]],
    },
  });
}

async function mountShell(path: string) {
  const router = ledgerRouter();
  await router.push(path);
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(Shell, {
    global: {
      plugins: [router, [VueQueryPlugin, { queryClient }]],
    },
  });
}

function yearPayload(year: number, expenseCents: number, categories: { category: string; amount_cents: number }[]): ExpenseYear {
  return {
    year,
    start: `${year}-01-01`,
    end: `${year}-12-31`,
    currencies: [
      {
        currency: "EUR",
        expense_cents: expenseCents,
        income_cents: 0,
        net_cents: -expenseCents,
        expense_by_category: categories,
        months: monthBuckets({}, year),
      },
    ],
  };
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
    expect(wrapper.get('[data-testid="no-data"]').text()).toContain("No data");
    expect(wrapper.get('[data-testid="nav-year"]').classes()).toContain("text-black");
    expect(wrapper.get('[data-testid="nav-home"]').classes()).toContain("text-black/45");
    expect(wrapper.find('[data-testid="add-expense"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="entry-auto"]').exists()).toBe(false);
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
          income_cents: 0,
          net_cents: -1500,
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
                income_cents: 0,
                net_cents: -1500,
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
          income_cents: 0,
          net_cents: -1000,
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
              income_cents: 0,
              net_cents: -1000,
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

  it("opens March home from the March column", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          income_cents: 0,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Groceries" } }),
        },
      ],
    });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-03-01",
      end: "2026-03-31",
      currencies: [
        {
          currency: "EUR",
          income_cents: 0,
          expense_cents: 1000,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          income_by_category: [],
        },
      ],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        {
          id: "1",
          type: "expense",
          amount_cents: 1000,
          currency: "EUR",
          payee: "March Shop",
          notes: "",
          category: "Groceries",
          payment_method: "card",
          occurred_at: "2026-03-10T12:00:00+00:00",
          created_at: "2026-03-10T12:00:00+00:00",
          updated_at: "2026-03-10T12:00:00+00:00",
        },
      ],
      next_cursor: null,
    });
    const wrapper = await mountShell("/year");
    await flushPromises();
    await wrapper.get('[data-testid="year-month-2026-03"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="home"]').exists()).toBe(true);
    expect(wrapper.text()).toContain("March 2026");
    expect(wrapper.text()).toContain("March Shop");
  });

  it("opens an empty February as no data", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          income_cents: 0,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Groceries" } }),
        },
      ],
    });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-02-01",
      end: "2026-02-28",
      currencies: [],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [], next_cursor: null });
    const wrapper = await mountShell("/year");
    await flushPromises();
    await wrapper.get('[data-testid="year-month-2026-02"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="home"]').text()).toContain("February 2026");
    expect(wrapper.get('[data-testid="no-data"]').text()).toContain("No data");
  });

  it("lists Groceries-only rows from a year category and pages on year", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 2000,
          income_cents: 0,
          net_cents: -2000,
          expense_by_category: [
            { category: "Groceries", amount_cents: 1500 },
            { category: "Transport", amount_cents: 500 },
          ],
          months: monthBuckets({ "2026-03": { cents: 2000, category: "Groceries" } }),
        },
      ],
    });
    const first = Array.from({ length: 8 }, (_, index) => ({
      id: `g${index}`,
      type: "expense" as const,
      amount_cents: 100,
      currency: "EUR",
      payee: `Groc ${index}`,
      notes: "",
      category: "Groceries",
      payment_method: "card",
      occurred_at: "2026-03-10T12:00:00+00:00",
      created_at: "2026-03-10T12:00:00+00:00",
      updated_at: "2026-03-10T12:00:00+00:00",
    }));
    vi.mocked(api.fetchEntries)
      .mockResolvedValueOnce({ items: first, next_cursor: "c1" })
      .mockResolvedValueOnce({
        items: [{ ...first[0]!, id: "g8", payee: "Groc 8" }],
        next_cursor: null,
      });
    const wrapper = await mountYear();
    await flushPromises();
    await wrapper.get('[data-testid="year-category-Groceries"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="year-page"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).toContain("Groc 0");
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).not.toContain("Transport");
    expect(api.fetchEntries).toHaveBeenCalledWith(null, 8, "2026-01-01", "2026-12-31", "Groceries");
    await wrapper.get('[data-testid="year-see-more"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="year-page"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).toContain("Groc 8");
  });

  it("shows the previous year total when that year has expenses", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03", "2025-12"] });
    vi.mocked(api.fetchExpenseYear).mockImplementation(async (year) => {
      if (year === "2025") {
        return yearPayload(2025, 2000, [{ category: "Groceries", amount_cents: 2000 }]);
      }
      return yearPayload(2026, 1500, [{ category: "Groceries", amount_cents: 1500 }]);
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-prior"]').text()).toContain("2025");
    expect(wrapper.get('[data-testid="year-prior"]').text()).toContain("20,00 EUR");
  });

  it("omits previous year when only 2026 has expenses", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue(yearPayload(2026, 1500, [{ category: "Groceries", amount_cents: 1500 }]));
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.find('[data-testid="year-prior"]').exists()).toBe(false);
  });

  it("outlines previous-year March expense", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03", "2025-03"] });
    vi.mocked(api.fetchExpenseYear).mockImplementation(async (year) => {
      if (year === "2025") {
        return {
          year: 2025,
          start: "2025-01-01",
          end: "2025-12-31",
          currencies: [
            {
              currency: "EUR",
              expense_cents: 800,
              income_cents: 0,
              net_cents: -800,
              expense_by_category: [{ category: "Groceries", amount_cents: 800 }],
              months: monthBuckets({ "2025-03": { cents: 800, category: "Groceries" } }, 2025),
            },
          ],
        };
      }
      return {
        year: 2026,
        start: "2026-01-01",
        end: "2026-12-31",
        currencies: [
          {
            currency: "EUR",
            expense_cents: 400,
            income_cents: 0,
            net_cents: -400,
            expense_by_category: [{ category: "Groceries", amount_cents: 400 }],
            months: monthBuckets({ "2026-03": { cents: 400, category: "Groceries" } }),
          },
        ],
      };
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-month-2026-03"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-month-prior-2026-03"]').exists()).toBe(true);
  });

  it("shows an income-only year instead of no data", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-06"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 0,
          income_cents: 180000,
          net_cents: 180000,
          expense_by_category: [],
          months: monthBuckets({ "2026-06": { cents: 0, category: "Salary", income: 180000 } }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.find('[data-testid="no-data"]').exists()).toBe(false);
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').exists()).toBe(true);
  });

  it("shows income and net under the year expense", async () => {
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1500,
          income_cents: 180000,
          net_cents: 178500,
          expense_by_category: [{ category: "Groceries", amount_cents: 1500 }],
          months: monthBuckets({ "2026-03": { cents: 1500, category: "Groceries", income: 180000 } }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-income"]').text()).toContain("1800,00 EUR");
    expect(wrapper.get('[data-testid="year-net"]').text()).toContain("1785,00 EUR");
  });

  it("shows Uncategorized share of year expense", async () => {
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          income_cents: 0,
          net_cents: -1000,
          expense_by_category: [
            { category: "Groceries", amount_cents: 750 },
            { category: "Uncategorized", amount_cents: 250 },
          ],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Groceries" } }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-uncategorized-share"]').text()).toContain("25%");
  });

  it("opens Uncategorized sheet from the year share figure", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          income_cents: 0,
          net_cents: -1000,
          expense_by_category: [
            { category: "Groceries", amount_cents: 750 },
            { category: "Uncategorized", amount_cents: 250 },
          ],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Groceries" } }),
        },
      ],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        {
          id: "u1",
          type: "expense",
          amount_cents: 150,
          currency: "EUR",
          payee: "Unknown 1",
          notes: "",
          category: "Uncategorized",
          payment_method: "card",
          occurred_at: "2026-03-10T12:00:00+00:00",
          created_at: "2026-03-10T12:00:00+00:00",
          updated_at: "2026-03-10T12:00:00+00:00",
        },
        {
          id: "u2",
          type: "expense",
          amount_cents: 100,
          currency: "EUR",
          payee: "Unknown 2",
          notes: "",
          category: "Uncategorized",
          payment_method: "card",
          occurred_at: "2026-03-09T12:00:00+00:00",
          created_at: "2026-03-09T12:00:00+00:00",
          updated_at: "2026-03-09T12:00:00+00:00",
        },
      ],
      next_cursor: null,
    });
    const wrapper = await mountYear();
    await flushPromises();
    await wrapper.get('[data-testid="year-uncategorized-share"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="year-page"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).toContain("Unknown 1");
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).toContain("Unknown 2");
    expect(wrapper.get('[data-testid="year-category-sheet"]').text()).not.toContain("Groceries");
    expect(api.fetchEntries).toHaveBeenCalledWith(null, 8, "2026-01-01", "2026-12-31", "Uncategorized");
  });

  it("shows average 50 and March peak for 400 plus 200", async () => {
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 600,
          income_cents: 0,
          net_cents: -600,
          expense_by_category: [{ category: "Groceries", amount_cents: 600 }],
          months: monthBuckets({
            "2026-03": { cents: 400, category: "Groceries" },
            "2026-04": { cents: 200, category: "Groceries" },
          }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-avg"]').text()).toContain("0,50 EUR");
    expect(wrapper.get('[data-testid="year-peak"]').text()).toContain("March");
    expect(wrapper.get('[data-testid="year-peak"]').text()).toContain("4,00 EUR");
  });

  it("enables previous year when that year is income only", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2025-06", "2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockImplementation(async (year) => {
      if (year === "2025") {
        return {
          year: 2025,
          start: "2025-01-01",
          end: "2025-12-31",
          currencies: [
            {
              currency: "EUR",
              expense_cents: 0,
              income_cents: 180000,
              net_cents: 180000,
              expense_by_category: [],
              months: monthBuckets({ "2025-06": { cents: 0, category: "Salary", income: 180000 } }, 2025),
            },
          ],
        };
      }
      return yearPayload(2026, 1500, [{ category: "Groceries", amount_cents: 1500 }]);
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="prev-year"]').classes()).toContain("cursor-pointer");
    expect(wrapper.get('[data-testid="prev-year"]').attributes("disabled")).toBeUndefined();
    expect(wrapper.find('[data-testid="year-month-prior-2026-03"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="year-prior"]').exists()).toBe(false);
    await wrapper.get('[data-testid="prev-year"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="year-label"]').text()).toBe("2025");
    expect(wrapper.get('[data-testid="year-income"]').text()).toContain("1800,00 EUR");
  });

  it("defaults to both series and can hide income or expense on the chart", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03", "2026-06"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1500,
          income_cents: 180000,
          net_cents: 178500,
          expense_by_category: [{ category: "Groceries", amount_cents: 1500 }],
          months: monthBuckets({
            "2026-03": { cents: 1500, category: "Groceries" },
            "2026-06": { cents: 0, category: "Salary", income: 180000 },
          }),
        },
      ],
    });
    const wrapper = await mountYear();
    await flushPromises();
    expect(wrapper.get('[data-testid="year-month-stack-2026-03"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="year-legend"]').text()).toContain("Groceries");
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').attributes("style")).toContain("100%");
    expect(wrapper.get('[data-testid="year-month-stack-2026-03"]').attributes("style")).not.toContain("100%");
    expect(wrapper.get('[data-testid="year-month-stack-2026-03"]').attributes("title")).toContain("15,00 EUR");
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').attributes("title")).toContain("1800,00 EUR");
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').attributes("title")).toContain("Income");
    await wrapper.get('[data-testid="year-series-expense"]').trigger("click");
    await flushPromises();
    expect(wrapper.find('[data-testid="year-month-income-2026-06"]').exists()).toBe(false);
    expect(wrapper.get('[data-testid="year-month-stack-2026-03"]').attributes("style")).toContain("100%");
    expect(wrapper.get('[data-testid="year-expense"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="year-income"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="year-net"]').exists()).toBe(false);
    await wrapper.get('[data-testid="year-series-income"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="year-month-stack-2026-03"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="year-legend"]').exists()).toBe(false);
    expect(wrapper.get('[data-testid="year-income"]').text()).toContain("1800,00 EUR");
    expect(wrapper.find('[data-testid="year-expense"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="year-categories"]').exists()).toBe(false);
    expect(wrapper.get('[data-testid="year-month-income-2026-06"]').attributes("style")).toContain("100%");
  });

  it("opens March from expense mode", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-03"] });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [
        {
          currency: "EUR",
          expense_cents: 1000,
          income_cents: 0,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          months: monthBuckets({ "2026-03": { cents: 1000, category: "Groceries" } }),
        },
      ],
    });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-03-01",
      end: "2026-03-31",
      currencies: [
        {
          currency: "EUR",
          income_cents: 0,
          expense_cents: 1000,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          income_by_category: [],
        },
      ],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        {
          id: "1",
          type: "expense",
          amount_cents: 1000,
          currency: "EUR",
          payee: "March Shop",
          notes: "",
          category: "Groceries",
          payment_method: "card",
          occurred_at: "2026-03-10T12:00:00+00:00",
          created_at: "2026-03-10T12:00:00+00:00",
          updated_at: "2026-03-10T12:00:00+00:00",
        },
      ],
      next_cursor: null,
    });
    const wrapper = await mountShell("/year");
    await flushPromises();
    await wrapper.get('[data-testid="year-series-expense"]').trigger("click");
    await wrapper.get('[data-testid="year-month-2026-03"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="home"]').exists()).toBe(true);
    expect(wrapper.text()).toContain("March 2026");
    expect(wrapper.text()).toContain("March Shop");
  });
});
