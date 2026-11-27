// Topic: sections and lessons with status, lock reasons and a status filter.
import { get } from "../api.js";
import { esc, meter, diffTag } from "../ui.js";

const FILTERS = [["all", "All"], ["todo", "To do"], ["completed", "Completed"], ["locked", "Locked"]];
const keep = {
  all: () => true,
  todo: (l) => !l.locked && l.status !== "completed",
  completed: (l) => l.status === "completed",
  locked: (l) => l.locked,
};

export async function render(main, topicId) {
  const t = await get(`/topics/${encodeURIComponent(topicId)}`);
  let filter = "all";

  const draw = () => {
    main.innerHTML = `
      <p class="crumbs"><a href="#/academy">Academy</a></p>
      <h1>${esc(t.title)}</h1>
      <p class="lede">${esc(t.summary)}</p>
      <p>${meter(t.mastery, t.band)}</p>
      <div class="filters" role="group" aria-label="Show lessons">${FILTERS.map(([k, label]) =>
        `<button class="chip" data-f="${k}" aria-pressed="${k === filter}">${label}</button>`).join("")}</div>
      ${t.sections.map((s) => section(s, filter)).join("")}`;
    main.querySelectorAll("[data-f]").forEach((b) =>
      b.addEventListener("click", () => { filter = b.dataset.f; draw(); }));
  };
  draw();
}

function section(s, filter) {
  const lessons = s.lessons.filter(keep[filter]);
  if (!lessons.length) return "";
  return `<section><h2>${esc(s.title)}</h2>
    <ul class="rows panel">${lessons.map(row).join("")}</ul></section>`;
}

function row(l) {
  const glyph = l.locked ? "locked" : l.review_due ? "due" : l.status;
  const label = l.locked ? "Locked" : l.review_due ? "Review due" : { new: "Not started", started: "In progress", completed: "Completed" }[l.status];
  const needs = l.locked
    ? `<p class="needs">Needs ${l.missing.map((m) => esc(m.title)).join(", ")}</p>` : "";
  return `<li class="lesson-row ${l.locked ? "locked" : ""}">
    <span class="glyph ${glyph}" role="img" aria-label="${label}" title="${label}"></span>
    <a href="#/lesson/${encodeURIComponent(l.id)}">${esc(l.title)}</a>
    <span class="hide-sm">${diffTag(l.difficulty)}</span>
    <span class="muted small hide-sm">${l.duration_min} min</span>
    ${meter(l.mastery, null, { label: false })}
    ${needs}</li>`;
}
