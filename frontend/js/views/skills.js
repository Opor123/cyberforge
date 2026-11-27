// Skill matrix drawn as depth levels: skills with no prerequisites sit at the
// surface; each prerequisite tier is one level deeper. Wires show requirements.
import { get } from "../api.js";
import { esc, meter, pct, bandName, lessonLink } from "../ui.js";

const depthName = (n) => (n === 0 ? "Surface" : `Level −${n}`);
const depthNote = (n) => (n === 0 ? "No prerequisite skills" : `Builds on ${n === 1 ? "the surface" : `level −${n - 1}`}`);

export async function render(main) {
  const data = await get("/skills");
  const byId = Object.fromEntries(data.skills.map((s) => [s.id, s]));
  let topic = "all";
  let selected = null;

  const draw = () => {
    const shown = data.skills.filter((s) => topic === "all" || s.topic_id === topic);
    const maxTier = Math.max(0, ...shown.map((s) => s.tier));
    const weak = data.skills.filter((s) => s.weak);
    main.innerHTML = `
      <h1>Skill matrix</h1>
      <p class="lede">Each skill's mastery comes from the lessons that teach it. Deeper levels build on the ones above.
        A red edge marks a skill you've attempted that is below ${pct(data.weak_line)}.</p>
      ${weak.length ? `<div class="panel" style="margin-bottom:24px"><strong>Weak spots:</strong>
        ${weak.map((s) => `<button class="chip" data-pick="${esc(s.id)}">${esc(s.title)} ${pct(s.mastery)}</button>`).join(" ")}</div>` : ""}
      <div class="filters" role="group" aria-label="Topic">
        <button class="chip" data-t="all" aria-pressed="${topic === "all"}">All topics</button>
        ${data.topics.map((t) => `<button class="chip" data-t="${esc(t.id)}" aria-pressed="${topic === t.id}">${esc(t.title)}</button>`).join("")}
      </div>
      ${shown.length ? `<div class="depths" id="depths">
        <svg class="wires" id="wires" aria-hidden="true"></svg>
        ${Array.from({ length: maxTier + 1 }, (_, n) => depthColumn(n, shown)).join("")}
      </div>` : `<div class="panel empty"><p>No skills defined for this topic yet.</p></div>`}
      <div id="detail"></div>`;

    main.querySelectorAll("[data-t]").forEach((b) =>
      b.addEventListener("click", () => { topic = b.dataset.t; draw(); }));
    main.querySelectorAll("[data-pick]").forEach((b) =>
      b.addEventListener("click", () => { selected = b.dataset.pick; topic = "all"; draw(); }));
    main.querySelectorAll("[data-skill]").forEach((b) =>
      b.addEventListener("click", () => {
        selected = selected === b.dataset.skill ? null : b.dataset.skill;
        draw();
      }));
    if (selected && byId[selected]) showDetail(main, byId[selected], byId);
    wire(main, shown, selected);
  };

  function depthColumn(n, shown) {
    const col = shown.filter((s) => s.tier === n);
    return `<section class="depth"><h3>${depthName(n)}</h3><p class="muted">${depthNote(n)}</p>
      <div class="stack">${col.map(card).join("") || `<p class="muted small">—</p>`}</div></section>`;
  }

  function card(s) {
    const cls = [s.locked && "locked", s.weak && "weak"].filter(Boolean).join(" ");
    const sub = s.locked ? "Locked: finish earlier lessons first"
      : `${s.lessons_completed}/${s.lessons.length} lessons, ${bandName(s.band)}`;
    return `<button class="skill ${cls}" data-skill="${esc(s.id)}" aria-pressed="${s.id === selected}">
      <span class="t">${esc(s.title)}</span>${meter(s.mastery, null)}
      <span class="sub">${esc(sub)}</span></button>`;
  }

  const onResize = () => document.getElementById("wires") && wire(main, data.skills.filter((s) => topic === "all" || s.topic_id === topic), selected);
  window.addEventListener("resize", onResize);
  window.addEventListener("hashchange", () => window.removeEventListener("resize", onResize), { once: true });
  draw();
}

// Curves from each required skill's right edge to the dependent skill's left edge.
function wire(main, shown, selected) {
  const box = main.querySelector("#depths");
  const svg = main.querySelector("#wires");
  if (!box || !svg) return;
  svg.setAttribute("width", box.scrollWidth);
  svg.setAttribute("height", box.scrollHeight);
  const el = (id) => box.querySelector(`[data-skill="${CSS.escape(id)}"]`);
  const paths = [];
  for (const s of shown) {
    const to = el(s.id);
    for (const req of s.requires) {
      const from = el(req);
      if (!to || !from) continue;
      const x1 = from.offsetLeft + from.offsetWidth, y1 = from.offsetTop + from.offsetHeight / 2;
      const x2 = to.offsetLeft, y2 = to.offsetTop + to.offsetHeight / 2;
      const mid = (x1 + x2) / 2;
      const lit = selected && (selected === s.id || selected === req);
      paths.push(`<path class="${lit ? "lit" : ""}" d="M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2}"/>`);
    }
  }
  svg.innerHTML = paths.join("");
}

async function showDetail(main, s, byId) {
  const box = main.querySelector("#detail");
  box.innerHTML = `<section class="panel detail" aria-live="polite">
    <h2 style="margin-top:0">${esc(s.title)}</h2>
    <p>${meter(s.mastery, s.band)} <span class="muted small">in ${esc(s.topic_title)}</span></p>
    ${s.requires.length ? `<p class="small">Builds on: ${s.requires.map((r) => esc(byId[r]?.title || r)).join(", ")}</p>` : ""}
    <h3>Lessons that teach it</h3>
    <ul>${s.lessons.map((l) => `<li>${lessonLink(l.id, l.title)} <span class="muted small">${l.status === "new" ? "not started" : l.status}</span></li>`).join("") || "<li class='muted'>None yet</li>"}</ul>
    <h3>Progress over time</h3><div id="spark"><p class="muted small">Loading…</p></div>
  </section>`;
  const hist = await get(`/skills/${encodeURIComponent(s.id)}/history`);
  box.querySelector("#spark").innerHTML = hist.length < 2
    ? `<p class="muted small">${hist.length ? "One data point so far." : "No history yet."} Each knowledge check adds a point.</p>`
    : spark(hist);
}

function spark(hist) {
  const w = 600, h = 80, pad = 4;
  const pts = hist.map((p, i) => `${pad + (i / (hist.length - 1)) * (w - 2 * pad)},${h - pad - p.mastery * (h - 2 * pad)}`);
  const line = (v) => { const y = h - pad - v * (h - 2 * pad); return `<line x1="0" x2="${w}" y1="${y}" y2="${y}"/>`; };
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" role="img"
    aria-label="Mastery from ${pct(hist[0].mastery)} to ${pct(hist.at(-1).mastery)}">
    ${[0.2, 0.5, 0.8].map(line).join("")}<polyline points="${pts.join(" ")}"/></svg>
    <p class="muted small">${hist.length} points, from ${pct(hist[0].mastery)} to ${pct(hist.at(-1).mastery)}. Dashed lines mark band edges.</p>`;
}
