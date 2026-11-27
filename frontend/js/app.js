// Phase 0: confirm the backend is reachable and list topics.
const $ = (sel) => document.querySelector(sel);

async function api(path) {
  const r = await fetch(`/api${path}`);
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
}

async function boot() {
  try {
    const h = await api("/health");
    $("#status").textContent = `online · schema v${h.schema_version} · ${h.content.lessons} lessons`;
    const topics = await api("/topics");
    $("#view").innerHTML = topics.length
      ? topics.map((t) => `<p>${t.title} — ${t.lesson_count} lessons</p>`).join("")
      : "<p>No topics loaded yet.</p>";
  } catch (e) {
    $("#status").textContent = "backend unreachable";
  }
}
boot();
