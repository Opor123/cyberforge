// Small shared helpers. Every value interpolated into HTML goes through esc().
const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
export const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ESC[c]);

export const pct = (x) => `${Math.round((x || 0) * 100)}%`;

const BAND_NAMES = { novice: "Novice", apprentice: "Apprentice", adept: "Adept", master: "Master" };
export const bandName = (b) => BAND_NAMES[b] || b;

// Segments match the bands: 0–.2, .2–.5, .5–.8, .8–1.
const SEGMENTS = [[0, 0.2], [0.2, 0.5], [0.5, 0.8], [0.8, 1]];
export function meter(value, band, { label = true } = {}) {
  const v = value || 0;
  const segs = SEGMENTS.map(([lo, hi]) => {
    const fill = Math.max(0, Math.min(1, (v - lo) / (hi - lo)));
    return `<i><b style="width:${(fill * 100).toFixed(1)}%"></b></i>`;
  }).join("");
  const text = label ? `<span>${pct(v)}${band ? ` ${esc(bandName(band))}` : ""}</span>` : "";
  return `<span class="meter-wrap" title="Mastery ${pct(v)}"><span class="meter" role="img" aria-label="Mastery ${pct(v)}">${segs}</span>${text}</span>`;
}

export const diffTag = (d) => `<span class="tag ${esc(d)}">${esc(d)}</span>`;

export function when(dueAt) {
  const due = new Date(dueAt.replace(" ", "T") + "Z");
  const days = Math.round((due - Date.now()) / 86400000);
  if (days < -1) return `${-days} days overdue`;
  if (days === -1) return "1 day overdue";
  if (days === 0) return "due today";
  if (days === 1) return "due tomorrow";
  return `in ${days} days`;
}

export const lessonLink = (id, title) => `<a href="#/lesson/${encodeURIComponent(id)}">${esc(title)}</a>`;

export function errorView(e) {
  return `<div class="panel empty"><p>Couldn't load this view: ${esc(e.message)}.</p>
    <p class="small">Check that the CyberForge server is running, then reload.</p></div>`;
}
