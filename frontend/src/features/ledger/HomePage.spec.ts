import { VueQueryPlugin, QueryClient } from "@tanstack/vue-query";
import { flushPromises, mount } from "@vue/test-utils";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";

import * as api from "./api";
import CaptureSheet from "./CaptureSheet.vue";
import AutoPage from "./AutoPage.vue";
import FindPage from "./FindPage.vue";
import HomePage from "./HomePage.vue";
import type { Balance, LedgerEntry } from "./types";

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
  createRecurring: vi.fn(),
  patchRecurring: vi.fn(),
  deleteRecurring: vi.fn(),
}));

function entry(partial: Partial<LedgerEntry> & { id: string; payee: string }): LedgerEntry {
  return {
    type: "expense",
    amount_cents: 100,
    currency: "EUR",
    category: "Uncategorized",
    notes: "",
    payment_method: "card",
    occurred_at: "2026-11-07T10:00:00+00:00",
    created_at: "2026-11-07T10:00:00+00:00",
    updated_at: "2026-11-07T10:00:00+00:00",
    source_rule_id: null,
    ...partial,
  };
}

const emptyBalance: Balance = {
  start: "2026-12-01",
  end: "2026-12-31",
  currencies: [
    {
      currency: "EUR",
      income_cents: 0,
      expense_cents: 0,
      net_cents: 0,
      expense_by_category: [],
      income_by_category: [],
    },
  ],
};

async function mountHome(path = "/") {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/", component: HomePage },
      { path: "/year", component: HomePage },
      { path: "/find", component: FindPage },
      { path: "/auto", component: AutoPage },
    ],
  });
  await router.push(path);
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(HomePage, {
    global: {
      plugins: [router, [VueQueryPlugin, { queryClient }]],
    },
  });
}

describe("HomePage", () => {
  beforeEach(() => {
    vi.useFakeTimers({ now: new Date("2026-12-05T12:00:00Z") });
    vi.mocked(api.fetchBalance).mockResolvedValue(emptyBalance);
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [], next_cursor: null });
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: [] });
    vi.mocked(api.fetchCategories).mockResolvedValue({ type: "expense", categories: ["Uncategorized", "Groceries", "Transport"] });
    vi.mocked(api.createEntry).mockResolvedValue(entry({ id: "new", payee: "Mercadona", category: "Groceries", amount_cents: 1250 }));
    vi.mocked(api.patchEntry).mockResolvedValue(entry({ id: "1", payee: "Shop", category: "Transport" }));
    vi.mocked(api.deleteEntry).mockResolvedValue(undefined);
    vi.mocked(api.fetchRecurring).mockResolvedValue([]);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("shows no data when the month is empty", async () => {
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.text()).toContain("December 2026");
    expect(wrapper.get('[data-testid="no-data"]').text()).toContain("No data");
    expect(wrapper.find('[data-testid="net"]').exists()).toBe(false);
    expect(wrapper.find('[data-testid="recent-list"]').exists()).toBe(false);
  });

  it("lists eight recent rows", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: Array.from({ length: 8 }, (_, index) => entry({ id: String(index), payee: `Shop ${index}` })),
      next_cursor: "cursor-1",
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="recent-list"]').findAll("li")).toHaveLength(8);
  });

  it("marks auto-posted rows and not manual ones", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        entry({ id: "g", payee: "Gym", source_rule_id: "rule-1" }),
        entry({ id: "m", payee: "Mercadona", source_rule_id: null }),
      ],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    const rows = wrapper.get('[data-testid="recent-list"]').findAll("li");
    expect(rows[0].get('[data-testid="entry-auto"]').text()).toBe("AUTO");
    expect(rows[1].find('[data-testid="entry-auto"]').exists()).toBe(false);
  });

  it("does not list November rows on December home", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-11"] });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-12-01") {
        return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
      }
      return { items: [entry({ id: "n", payee: "Nov Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.text()).toContain("Dec Shop");
    expect(wrapper.text()).not.toContain("Nov Shop");
  });

  it("enables previous only when November also has data", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-11"] });
    vi.mocked(api.fetchBalance).mockImplementation(async (start) => {
      if (start === "2026-11-01") {
        return { ...emptyBalance, start: "2026-11-01", end: "2026-11-30" };
      }
      return emptyBalance;
    });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-11-01") {
        return { items: [entry({ id: "n", payee: "Nov Shop" })], next_cursor: null };
      }
      return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="prev-month"]').attributes("disabled")).toBeUndefined();
    expect(wrapper.get('[data-testid="next-month"]').attributes("disabled")).toBeDefined();
    await wrapper.get('[data-testid="prev-month"]').trigger("click");
    await flushPromises();
    expect(wrapper.text()).toContain("November 2026");
    expect(wrapper.get('[data-testid="prev-month"]').attributes("disabled")).toBeDefined();
    expect(wrapper.get('[data-testid="next-month"]').attributes("disabled")).toBeUndefined();
  });

  it("shows no data after picking an empty November", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12"] });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-11-01") {
        return { items: [], next_cursor: null };
      }
      return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="prev-month"]').classes()).not.toContain("cursor-pointer");
    const picker = wrapper.get('[data-testid="month-picker"]');
    await picker.setValue("2026-11");
    await picker.trigger("change");
    await flushPromises();
    expect(wrapper.get('[data-testid="no-data"]').text()).toContain("No data");
  });

  it("picking October changes the visible period", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-10"] });
    vi.mocked(api.fetchBalance).mockImplementation(async (start) => {
      if (start === "2026-10-01") {
        return { ...emptyBalance, start: "2026-10-01", end: "2026-10-31" };
      }
      return emptyBalance;
    });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-10-01") {
        return { items: [entry({ id: "o", payee: "Oct Shop" })], next_cursor: null };
      }
      return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome();
    await flushPromises();
    const picker = wrapper.get('[data-testid="month-picker"]');
    await picker.setValue("2026-10");
    await picker.trigger("change");
    await flushPromises();
    expect(wrapper.text()).toContain("October 2026");
    expect(wrapper.text()).toContain("Oct Shop");
  });

  it("defaults occurrence to today on the current month", async () => {
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="add-expense"]').trigger("click");
    await flushPromises();
    const dateInput = wrapper.get('[data-testid="occurred-at"]');
    expect((dateInput.element as HTMLInputElement).value).toBe("2026-12-05");
    expect(dateInput.attributes("max")).toBe("2026-12-05");
  });

  it("defaults occurrence to the first of a past month and stays there after save", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-10"] });
    vi.mocked(api.createEntry).mockResolvedValue(
      entry({
        id: "new",
        payee: "Mercadona",
        category: "Groceries",
        amount_cents: 1250,
        occurred_at: "2026-10-01T11:00:00+00:00",
      }),
    );
    vi.mocked(api.fetchBalance).mockImplementation(async (start) => {
      if (start === "2026-10-01") {
        return { ...emptyBalance, start: "2026-10-01", end: "2026-10-31" };
      }
      return emptyBalance;
    });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-10-01") {
        return {
          items: [
            entry({ id: "o", payee: "Oct Shop" }),
            entry({
              id: "new",
              payee: "Mercadona",
              category: "Groceries",
              amount_cents: 1250,
              occurred_at: "2026-10-01T11:00:00+00:00",
            }),
          ],
          next_cursor: null,
        };
      }
      return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome();
    await flushPromises();
    const picker = wrapper.get('[data-testid="month-picker"]');
    await picker.setValue("2026-10");
    await picker.trigger("change");
    await flushPromises();
    await wrapper.get('[data-testid="add-expense"]').trigger("click");
    await flushPromises();
    const sheet = wrapper.getComponent(CaptureSheet);
    expect((sheet.get('[data-testid="occurred-at"]').element as HTMLInputElement).value).toBe("2026-10-01");
    await sheet.get('[data-testid="amount"]').setValue("12,50");
    await sheet.get('[data-testid="payee"]').setValue("Mercadona");
    await sheet.get('[data-testid="category"]').setValue("Groceries");
    await sheet.get("form").trigger("submit");
    await flushPromises();
    expect(api.createEntry).toHaveBeenCalledWith(
      expect.objectContaining({ occurred_at: "2026-10-01", payee: "Mercadona" }),
    );
    expect(wrapper.text()).toContain("October 2026");
    expect(wrapper.text()).toContain("Mercadona");
  });

  it("loads older rows via next_cursor without duplicating the first eight", async () => {
    const first = Array.from({ length: 8 }, (_, index) => entry({ id: `a${index}`, payee: `A ${index}` }));
    const second = Array.from({ length: 4 }, (_, index) => entry({ id: `b${index}`, payee: `B ${index}` }));
    vi.mocked(api.fetchEntries)
      .mockResolvedValueOnce({ items: first, next_cursor: "c1" })
      .mockResolvedValueOnce({ items: second, next_cursor: null });
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="see-more"]').trigger("click");
    await flushPromises();
    const labels = wrapper.get('[data-testid="recent-list"]').findAll("li").map((node) => node.text());
    expect(labels.filter((text) => text.includes("A 0"))).toHaveLength(1);
    expect(labels.some((text) => text.includes("B 0"))).toBe(true);
    expect(wrapper.get('[data-testid="recent-list"]').findAll("li")).toHaveLength(12);
    expect(wrapper.find('a[href="/entries"]').exists()).toBe(false);
    const rows = wrapper.findAll('[data-testid="entry-row"]');
    const lastRow = rows.at(-1);
    if (!lastRow) {
      throw new Error("expected at least one entry row");
    }
    await lastRow.trigger("click");
    await flushPromises();
    expect(wrapper.find('[data-testid="edit-sheet"]').exists()).toBe(true);
  });

  it("uses a light page, pointer cursors, and FAB clearance", async () => {
    const wrapper = await mountHome();
    await flushPromises();
    const home = wrapper.get('[data-testid="home"]');
    expect(home.classes()).toContain("bg-white");
    expect(home.classes()).toContain("text-black");
    expect(home.classes()).toContain("pb-28");
    expect(wrapper.get('[data-testid="add-expense"]').classes()).toContain("cursor-pointer");
    expect(wrapper.get('[data-testid="add-expense"]').classes()).toContain("bg-black");
    expect(wrapper.get('[data-testid="add-income"]').classes()).toContain("cursor-pointer");
    expect(wrapper.get('[data-testid="add-income"]').classes()).not.toContain("bg-emerald-600");
    const fabBar = wrapper.get('[data-testid="add-expense"]').element.parentElement;
    expect(fabBar?.className).toContain("bottom-4");
    expect(fabBar?.className).toContain("left-1/2");
  });

  it("uses a pointer cursor on edit", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Shop" })],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="entry-row"]').classes()).toContain("cursor-pointer");
  });

  it("saves a grocery expense from the capture sheet", async () => {
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="add-expense"]').trigger("click");
    await flushPromises();
    const sheet = wrapper.getComponent(CaptureSheet);
    await sheet.get('[data-testid="amount"]').setValue("12,50");
    await sheet.get('[data-testid="payee"]').setValue("Mercadona");
    await sheet.get('[data-testid="category"]').setValue("Groceries");
    await sheet.get("form").trigger("submit");
    await flushPromises();
    expect(api.createEntry).toHaveBeenCalledWith({
      type: "expense",
      amount: "12,50",
      payee: "Mercadona",
      notes: "",
      category: "Groceries",
      currency: "EUR",
      occurred_at: "2026-12-05",
    });
  });

  it("saves and shows notes on a listed expense", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        entry({
          id: "1",
          payee: "Mercadillo Navidad",
          notes: "Panetone y Trenza",
          category: "Groceries",
          amount_cents: 4580,
        }),
      ],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="notes"]').text()).toContain("Panetone y Trenza");
    await wrapper.get('[data-testid="add-expense"]').trigger("click");
    await flushPromises();
    const sheet = wrapper.getComponent(CaptureSheet);
    await sheet.get('[data-testid="amount"]').setValue("45.8");
    await sheet.get('[data-testid="payee"]').setValue("Mercadillo Navidad");
    await sheet.get('[data-testid="notes"]').setValue("Panetone y Trenza");
    await sheet.get("form").trigger("submit");
    await flushPromises();
    expect(api.createEntry).toHaveBeenCalledWith({
      type: "expense",
      amount: "45.8",
      payee: "Mercadillo Navidad",
      notes: "Panetone y Trenza",
      category: "Uncategorized",
      currency: "EUR",
      occurred_at: "2026-12-05",
    });
  });

  it("shows EUR and USD month totals separately", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Shop" })],
      next_cursor: null,
    });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-11-01",
      end: "2026-11-30",
      currencies: [
        {
          currency: "EUR",
          income_cents: 0,
          expense_cents: 1000,
          net_cents: -1000,
          expense_by_category: [{ category: "Groceries", amount_cents: 1000 }],
          income_by_category: [],
        },
        {
          currency: "USD",
          income_cents: 0,
          expense_cents: 500,
          net_cents: -500,
          expense_by_category: [{ category: "Food & Drinks", amount_cents: 500 }],
          income_by_category: [],
        },
      ],
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="currency-EUR"]').text()).toContain("EUR");
    expect(wrapper.get('[data-testid="currency-EUR"]').text()).toContain("10,00 EUR");
    expect(wrapper.get('[data-testid="currency-USD"]').text()).toContain("USD");
    expect(wrapper.get('[data-testid="currency-USD"]').text()).toContain("5,00 USD");
  });

  it("income capture excludes Groceries", async () => {
    vi.mocked(api.fetchCategories).mockImplementation(async (type) => {
      if (type === "income") {
        return { type: "income", categories: ["Uncategorized", "Salary"] };
      }
      return { type: "expense", categories: ["Uncategorized", "Groceries"] };
    });
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="add-income"]').trigger("click");
    await flushPromises();
    const options = wrapper.get('[data-testid="category"]').findAll("option").map((node) => node.text());
    expect(options).toContain("Salary");
    expect(options).not.toContain("Groceries");
  });

  it("recategorizes Uncategorized to Transport", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Shop", category: "Uncategorized" })],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="entry-row"]').trigger("click");
    await flushPromises();
    await wrapper.get('[data-testid="edit-category"]').setValue("Transport");
    await wrapper.get('[data-testid="edit-sheet"]').get("form").trigger("submit");
    await flushPromises();
    expect(api.patchEntry).toHaveBeenCalledWith("1", {
      category: "Transport",
      payee: "Shop",
      notes: "",
    });
  });

  it("shows occurrence date on each row", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        entry({
          id: "1",
          payee: "Mercadona",
          occurred_at: "2026-10-15T12:00:00+00:00",
          updated_at: "2026-12-05T12:00:00+00:00",
        }),
      ],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    expect(wrapper.get('[data-testid="occurred-at"]').text()).toBe("15 OCT 2026");
    expect(wrapper.text()).not.toContain("5 DEC 2026");
  });

  it("edits merchant and notes without leaving October", async () => {
    const october = entry({
      id: "1",
      payee: "Mercadona",
      category: "Groceries",
      occurred_at: "2026-10-15T12:00:00+00:00",
      updated_at: "2026-10-15T12:00:00+00:00",
    });
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-10"] });
    vi.mocked(api.fetchBalance).mockImplementation(async (start) => {
      if (start === "2026-10-01") {
        return { ...emptyBalance, start: "2026-10-01", end: "2026-10-31" };
      }
      return emptyBalance;
    });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-10-01") {
        return { items: [october], next_cursor: null };
      }
      return { items: [], next_cursor: null };
    });
    vi.mocked(api.patchEntry).mockResolvedValue({
      ...october,
      payee: "Mercadillo Navidad",
      notes: "Panetone y Trenza",
      updated_at: "2026-12-05T12:00:00+00:00",
    });
    const wrapper = await mountHome();
    await flushPromises();
    const picker = wrapper.get('[data-testid="month-picker"]');
    await picker.setValue("2026-10");
    await picker.trigger("change");
    await flushPromises();
    await wrapper.get('[data-testid="entry-row"]').trigger("click");
    await flushPromises();
    await wrapper.get('[data-testid="edit-payee"]').setValue("Mercadillo Navidad");
    await wrapper.get('[data-testid="edit-notes"]').setValue("Panetone y Trenza");
    expect(wrapper.find('[data-testid="edit-updated"]').exists()).toBe(false);
    await wrapper.get('[data-testid="edit-sheet"]').get("form").trigger("submit");
    await flushPromises();
    expect(api.patchEntry).toHaveBeenCalledWith("1", {
      category: "Groceries",
      payee: "Mercadillo Navidad",
      notes: "Panetone y Trenza",
    });
    expect(wrapper.text()).toContain("October 2026");
  });

  it("removes a row after confirm delete", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Shop" })],
      next_cursor: null,
    });
    const wrapper = await mountHome();
    await flushPromises();
    await wrapper.get('[data-testid="entry-row"]').trigger("click");
    await flushPromises();
    await wrapper.get('[data-testid="edit-delete"]').trigger("click");
    await wrapper.get('[data-testid="confirm-delete-yes"]').trigger("click");
    await flushPromises();
    expect(api.deleteEntry).toHaveBeenCalledWith("1");
  });

  it("opens November from the month query", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-12", "2026-11"] });
    vi.mocked(api.fetchBalance).mockImplementation(async (start) => {
      if (start === "2026-11-01") {
        return { ...emptyBalance, start: "2026-11-01", end: "2026-11-30" };
      }
      return emptyBalance;
    });
    vi.mocked(api.fetchEntries).mockImplementation(async (_cursor, _limit, start) => {
      if (start === "2026-11-01") {
        return { items: [entry({ id: "n", payee: "Nov Shop" })], next_cursor: null };
      }
      return { items: [entry({ id: "d", payee: "Dec Shop" })], next_cursor: null };
    });
    const wrapper = await mountHome("/?month=2026-11");
    await flushPromises();
    expect(wrapper.text()).toContain("November 2026");
    expect(wrapper.text()).toContain("Nov Shop");
  });

  it("defaults to the current month when the query is invalid", async () => {
    const wrapper = await mountHome("/?month=not-a-month");
    await flushPromises();
    expect(wrapper.text()).toContain("December 2026");
  });

  it("lists expense shares under expense and salary under income", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Shop" })],
      next_cursor: null,
    });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-11-01",
      end: "2026-11-30",
      currencies: [
        {
          currency: "EUR",
          income_cents: 180000,
          expense_cents: 1500,
          net_cents: 178500,
          expense_by_category: [
            { category: "Groceries", amount_cents: 1000 },
            { category: "Transport", amount_cents: 500 },
          ],
          income_by_category: [{ category: "Salary", amount_cents: 180000 }],
        },
      ],
    });
    const wrapper = await mountHome();
    await flushPromises();
    const expenses = wrapper.get('[data-testid="expense-categories"]').text();
    expect(expenses).toContain("Groceries");
    expect(expenses).toContain("Transport");
    expect(expenses).not.toContain("Salary");
    expect(wrapper.get('[data-testid="income-categories"]').text()).toContain("Salary");
    expect(wrapper.get('[data-testid="income-categories"]').text()).not.toContain("Groceries");
    expect(wrapper.get('[data-testid="home-category-Groceries"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="home-category-Transport"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="home-category-Salary"]').exists()).toBe(false);
  });

  it("lists November Groceries only from a home category sheet and pages on home", async () => {
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: ["2026-11"] });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-11-01",
      end: "2026-11-30",
      currencies: [
        {
          currency: "EUR",
          income_cents: 180000,
          expense_cents: 1500,
          net_cents: 178500,
          expense_by_category: [
            { category: "Groceries", amount_cents: 1000 },
            { category: "Transport", amount_cents: 500 },
          ],
          income_by_category: [{ category: "Salary", amount_cents: 180000 }],
        },
      ],
    });
    const first = Array.from({ length: 8 }, (_, index) =>
      entry({
        id: `g${index}`,
        payee: `Groc ${index}`,
        category: "Groceries",
        occurred_at: "2026-11-10T12:00:00+00:00",
      }),
    );
    vi.mocked(api.fetchEntries)
      .mockResolvedValueOnce({
        items: [
          entry({ id: "mix", payee: "Shop", category: "Groceries" }),
          entry({ id: "bus", payee: "Bus", category: "Transport" }),
        ],
        next_cursor: null,
      })
      .mockResolvedValueOnce({ items: first, next_cursor: "c1" })
      .mockResolvedValueOnce({
        items: [entry({ id: "g8", payee: "Groc 8", category: "Groceries" })],
        next_cursor: null,
      });
    const wrapper = await mountHome("/?month=2026-11");
    await flushPromises();
    await wrapper.get('[data-testid="home-category-Groceries"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="home"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="home-category-sheet"]').text()).toContain("Groc 0");
    expect(wrapper.get('[data-testid="home-category-sheet"]').text()).not.toContain("Bus");
    expect(wrapper.get('[data-testid="home-category-sheet"]').text()).not.toContain("Salary");
    expect(api.fetchEntries).toHaveBeenCalledWith(null, 8, "2026-11-01", "2026-11-30", "Groceries");
    await wrapper.get('[data-testid="home-see-more"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="home"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="home-category-sheet"]').text()).toContain("Groc 8");
  });
});
