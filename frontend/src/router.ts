import { createRouter, createWebHistory } from "vue-router";

import FindPage from "./features/ledger/FindPage.vue";
import HomePage from "./features/ledger/HomePage.vue";
import YearPage from "./features/ledger/YearPage.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "home", component: HomePage },
    { path: "/year", name: "year", component: YearPage },
    { path: "/find", name: "find", component: FindPage },
  ],
});
