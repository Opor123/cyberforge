// Academy: topics grouped by track, plus full-text search across lessons.
import { get } from "../api.js";
import { esc, meter } from "../ui.js";

const TRACKS = [
  ["foundations", "Foundations", "How computers, networks and code work, before breaking them."],
  ["offensive", "Ethical hacking", "Attack techniques, how to test them legally, and how they're fixed."],
  ["ai", "AI security", "Attacking and defending machine-learning systems."],
];

export async function render(main) {
  const topics = await get("/topics");
  main.innerHTML = `
    <h1>Academy</h1>
    <p class="lede">Every topic runs from beginner to expert. Lessons unlock when their prerequisites are complete.</p>
    <form id="search" role="search" style="margin-bottom:8px">
      <label for="q" class="small muted">Search lessons</label><br>
      <input id="q" type="search" minlength="2" maxlength="100" autocomplete="off"
        style="width:min(480px,100%);padding:9px 12px;border-radius:4px;border:1px solid var(--seam);background:var(--slab);color:var(--text);font:inherit">
    </form>
    <div id="hits"></div>
    ${topics.length ? TRACKS.map(([id, title, blurb]) => track(id, title, blurb, topics)).join("")
      : `<div class="panel empty"><p>No topics are loaded yet. Add them under <code>content/topics/</code>.</p></div>`}`;

  const input = main.querySelector("#q");
  const hits = main.querySelector("#hits");
  let timer;
  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => search(input.value.trim(), hits), 250);
  });
  main.querySelector("#search").addEventListener("submit", (e) => e.preventDefault());
}

function track(id, title, blurb, topics) {
  const list = topics.filter((t) => t.track === id);
  if (!list.length) return "";
  return `<section class="track">
    <h2>${esc(title)}</h2><p class="muted" style="margin-top:-6px">${esc(blurb)}</p>
    <ul class="rows panel">${list.map((t) => `<li class="topic-row">
      <div><a href="#/topic/${encodeURIComponent(t.id)}"><strong>${esc(t.title)}</strong></a>
        <p class="reason">${esc(t.summary)}</p></div>
      <span class="muted small hide-sm">${t.completed}/${t.lesson_count} lessons</span>
      ${meter(t.mastery, t.band)}</li>`).join("")}</ul></section>`;
}

async function search(q, out) {
  if (q.length < 2) { out.innerHTML = ""; return; }
  const results = await get(`/search?q=${encodeURIComponent(q)}`);
  // Snippets are escaped, then only the server's <mark> tags are restored.
  const snip = (s) => esc(s).replaceAll("&lt;mark&gt;", "<mark>").replaceAll("&lt;/mark&gt;", "</mark>");
  out.innerHTML = results.length
    ? `<ul class="rows panel" style="margin-bottom:8px">${results.map((r) => `<li>
        <a href="#/lesson/${encodeURIComponent(r.ref_id)}"><strong>${esc(r.title)}</strong></a>
        <p class="reason">${snip(r.snippet)}</p></li>`).join("")}</ul>`
    : `<p class="muted small">No lessons match “${esc(q)}”.</p>`;
}
