import { createRouter, createWebHistory } from "vue-router";

import HomePage from "./features/ledger/HomePage.vue";
import YearPage from "./features/ledger/YearPage.vue";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "home", component: HomePage },
    { path: "/year", name: "year", component: YearPage },
  ],
});
