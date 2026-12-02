// Hash router. Each view module exports render(main, ...params) and returns a promise.
import { get } from "./api.js";
import { errorView } from "./ui.js";
import * as home from "./views/home.js";
import * as academy from "./views/academy.js";
import * as topic from "./views/topic.js";
import * as lesson from "./views/lesson.js";
import * as skills from "./views/skills.js";
import * as profile from "./views/profile.js";

const ROUTES = [
  [/^#?\/?$/, home, "home"],
  [/^#\/academy$/, academy, "academy"],
  [/^#\/topic\/([^/]+)$/, topic, "academy"],
  [/^#\/lesson\/([^/]+)$/, lesson, "academy"],
  [/^#\/skills$/, skills, "skills"],
  [/^#\/profile$/, profile, "profile"],
];

const main = document.getElementById("view");

async function route() {
  const hash = location.hash || "#/";
  let view = null, nav = null, params = [];
  for (const [re, v, n] of ROUTES) {
    const m = hash.match(re);
    if (m) { view = v; nav = n; params = m.slice(1); break; }
  }
  document.querySelectorAll("[data-nav]").forEach((a) => {
    if (a.dataset.nav === nav) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  if (!view) {
    main.innerHTML = `<div class="panel empty"><p>There's no page at this address.</p><a href="#/">Go to Today</a></div>`;
    return;
  }
  main.innerHTML = `<p class="muted">Loading…</p>`;
  try {
    await view.render(main, ...params.map(decodeURIComponent));
  } catch (e) {
    main.innerHTML = errorView(e);
  }
  window.scrollTo(0, 0);
}

async function status() {
  const el = document.getElementById("status");
  try {
    const h = await get("/health");
    el.textContent = `Online, ${h.content.lessons} lessons`;
  } catch {
    el.textContent = "Server unreachable";
    el.classList.add("down");
  }
}

window.addEventListener("hashchange", route);
route();
status();
