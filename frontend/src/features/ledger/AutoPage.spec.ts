import { VueQueryPlugin, QueryClient } from "@tanstack/vue-query";
import { flushPromises, mount } from "@vue/test-utils";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";

import * as api from "./api";
import AutoPage from "./AutoPage.vue";
import FindPage from "./FindPage.vue";
import HomePage from "./HomePage.vue";
import YearPage from "./YearPage.vue";
import type { RecurringRule } from "./types";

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

const gym: RecurringRule = {
  id: "rule-1",
  type: "expense",
  amount_cents: 4500,
  currency: "EUR",
  payee: "Gym",
  notes: "",
  category: "Subscriptions",
  day_of_month: 1,
  enabled: true,
  created_on: "2026-11-01",
  next_due: "2027-01-01",
};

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

async function mountAuto() {
  const router = ledgerRouter();
  await router.push("/auto");
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(AutoPage, {
    global: {
      plugins: [router, [VueQueryPlugin, { queryClient }]],
    },
  });
}

describe("AutoPage", () => {
  beforeEach(() => {
    vi.mocked(api.fetchRecurring).mockResolvedValue([]);
    vi.mocked(api.fetchCategories).mockResolvedValue({ type: "expense", categories: ["Uncategorized", "Subscriptions"] });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-12-01",
      end: "2026-12-31",
      currencies: [],
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [], next_cursor: null });
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: [] });
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it("shows no data when empty", async () => {
    const wrapper = await mountAuto();
    await flushPromises();
    expect(wrapper.get("[data-testid=auto-empty]").text()).toBe("No data");
    expect(wrapper.find("[data-testid=add-expense]").exists()).toBe(false);
    expect(wrapper.find("[data-testid=add-income]").exists()).toBe(false);
  });

  it("lists created and next dates", async () => {
    vi.mocked(api.fetchRecurring).mockResolvedValue([gym]);
    const wrapper = await mountAuto();
    await flushPromises();
    expect(wrapper.text()).toContain("Gym");
    expect(wrapper.get("[data-testid=auto-created]").text()).toContain("2026");
    expect(wrapper.get("[data-testid=auto-next]").text()).toContain("2027");
  });

  it("creates a rule from AUTO", async () => {
    vi.mocked(api.createRecurring).mockResolvedValue(gym);
    vi.mocked(api.fetchRecurring).mockResolvedValueOnce([]).mockResolvedValue([gym]);
    const wrapper = await mountAuto();
    await flushPromises();
    await wrapper.get("[data-testid=auto-add]").trigger("click");
    await wrapper.get("[data-testid=auto-amount]").setValue("45");
    await wrapper.get("[data-testid=auto-payee]").setValue("Gym");
    await wrapper.get("[data-testid=auto-day]").setValue("1");
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    expect(api.createRecurring).toHaveBeenCalled();
    expect(wrapper.text()).toContain("Gym");
  });

  it("edits decimal amount not raw minor units", async () => {
    vi.mocked(api.fetchRecurring).mockResolvedValue([gym]);
    vi.mocked(api.patchRecurring).mockResolvedValue({ ...gym, amount_cents: 4500 });
    const wrapper = await mountAuto();
    await flushPromises();
    await wrapper.get("[data-testid=auto-edit]").trigger("click");
    await flushPromises();
    expect((wrapper.get("[data-testid=auto-amount]").element as HTMLInputElement).value).toBe("45,00");
    expect(wrapper.get("[data-testid=auto-type]").attributes("disabled")).toBeDefined();
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    expect(api.patchRecurring).toHaveBeenCalledWith(
      "rule-1",
      expect.objectContaining({ amount: "45,00", payee: "Gym", day_of_month: 1 }),
    );
  });
});
