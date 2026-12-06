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
import type { LedgerEntry } from "./types";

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
    category: "Groceries",
    notes: "",
    payment_method: "card",
    occurred_at: "2026-10-15T12:00:00+00:00",
    created_at: "2026-10-15T12:00:00+00:00",
    updated_at: "2026-10-15T12:00:00+00:00",
    source_rule_id: null,
    ...partial,
  };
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

async function mountFind() {
  const router = ledgerRouter();
  await router.push("/find");
  await router.isReady();
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return mount(FindPage, {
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

describe("FindPage", () => {
  beforeEach(() => {
    vi.useFakeTimers({ now: new Date("2026-12-05T12:00:00Z") });
    vi.mocked(api.fetchEntries).mockReset();
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [], next_cursor: null });
    vi.mocked(api.fetchEntryMonths).mockResolvedValue({ months: [] });
    vi.mocked(api.fetchBalance).mockResolvedValue({
      start: "2026-12-01",
      end: "2026-12-31",
      currencies: [],
    });
    vi.mocked(api.fetchExpenseYear).mockResolvedValue({
      year: 2026,
      start: "2026-01-01",
      end: "2026-12-31",
      currencies: [],
    });
    vi.mocked(api.fetchCategories).mockResolvedValue({ type: "expense", categories: ["Groceries"] });
    vi.mocked(api.fetchRecurring).mockResolvedValue([]);
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("opens find from home without capture controls", async () => {
    const wrapper = await mountShell("/");
    await flushPromises();
    await wrapper.get('[data-testid="nav-find"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="find"]').exists()).toBe(true);
    expect(wrapper.get('[data-testid="nav-find"]').classes()).toContain("text-black");
    expect(wrapper.find('[data-testid="add-expense"]').exists()).toBe(false);
  });

  it("opens AUTO from home without capture controls", async () => {
    const wrapper = await mountShell("/");
    await flushPromises();
    await wrapper.get('[data-testid="nav-auto"]').trigger("click");
    await flushPromises();
    expect(wrapper.get('[data-testid="auto"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="add-expense"]').exists()).toBe(false);
  });

  it("marks auto-posted find rows", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "g", payee: "Gym", source_rule_id: "rule-1" })],
      next_cursor: null,
    });
    const wrapper = await mountFind();
    await wrapper.get('[data-testid="find-payee"]').setValue("Gym");
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    expect(wrapper.get('[data-testid="entry-auto"]').text()).toBe("AUTO");
  });

  it("does not list rows until a query is submitted", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [entry({ id: "1", payee: "Lidl" })],
      next_cursor: null,
    });
    const wrapper = await mountFind();
    await flushPromises();
    expect(api.fetchEntries).not.toHaveBeenCalled();
    expect(wrapper.find('[data-testid="find-list"]').exists()).toBe(false);
  });

  it("lists Mercadona across months and omits Lidl", async () => {
    vi.mocked(api.fetchEntries).mockResolvedValue({
      items: [
        entry({ id: "oct", payee: "Mercadona", occurred_at: "2026-10-15T12:00:00+00:00" }),
        entry({ id: "mar", payee: "Mercadona", occurred_at: "2025-03-10T12:00:00+00:00" }),
      ],
      next_cursor: null,
    });
    const wrapper = await mountFind();
    await wrapper.get('[data-testid="find-payee"]').setValue("mercadona");
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    expect(api.fetchEntries).toHaveBeenCalledWith(null, 8, undefined, undefined, undefined, "mercadona");
    const list = wrapper.get('[data-testid="find-list"]').text();
    expect(list).toContain("Mercadona");
    expect(list).not.toContain("Lidl");
  });

  it("pages older matching rows", async () => {
    const first = Array.from({ length: 8 }, (_, index) =>
      entry({ id: `a${index}`, payee: "Mercadona", occurred_at: `2026-10-${String(16 - index).padStart(2, "0")}T12:00:00+00:00` }),
    );
    vi.mocked(api.fetchEntries)
      .mockResolvedValueOnce({ items: first, next_cursor: "c1" })
      .mockResolvedValueOnce({
        items: [entry({ id: "older", payee: "Mercadona", occurred_at: "2025-03-10T12:00:00+00:00" })],
        next_cursor: null,
      });
    const wrapper = await mountFind();
    await wrapper.get('[data-testid="find-payee"]').setValue("Mercadona");
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    await wrapper.get('[data-testid="see-more"]').trigger("click");
    await flushPromises();
    expect(api.fetchEntries).toHaveBeenCalledWith("c1", 8, undefined, undefined, undefined, "Mercadona");
    expect(wrapper.get('[data-testid="find-list"]').text()).toContain("10 MAR 2025");
  });

  it("edits payee without moving the October occurrence", async () => {
    const october = entry({
      id: "1",
      payee: "Mercadona",
      occurred_at: "2026-10-15T12:00:00+00:00",
    });
    vi.mocked(api.fetchEntries).mockResolvedValue({ items: [october], next_cursor: null });
    vi.mocked(api.patchEntry).mockResolvedValue({
      ...october,
      payee: "Mercadillo Navidad",
      updated_at: "2026-12-05T12:00:00+00:00",
    });
    const wrapper = await mountFind();
    await wrapper.get('[data-testid="find-payee"]').setValue("Mercadona");
    await wrapper.get("form").trigger("submit");
    await flushPromises();
    await wrapper.get('[data-testid="entry-row"]').trigger("click");
    await flushPromises();
    await wrapper.get('[data-testid="edit-payee"]').setValue("Mercadillo Navidad");
    await wrapper.get('[data-testid="edit-sheet"]').get("form").trigger("submit");
    await flushPromises();
    expect(api.patchEntry).toHaveBeenCalledWith("1", {
      category: "Groceries",
      payee: "Mercadillo Navidad",
      notes: "",
    });
    expect(wrapper.get('[data-testid="occurred-at"]').text()).toBe("15 OCT 2026");
  });
});
