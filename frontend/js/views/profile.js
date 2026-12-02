// Operator profile: level, rank, streak, stats, achievements, XP history.
import { get, patch } from "../api.js";
import { esc, xpBar, streakText } from "../ui.js";

const STATS = [
  ["lessons_completed", "Lessons completed"], ["lessons_mastered", "Lessons mastered"],
  ["skills_mastered", "Skills mastered"], ["reviews_passed", "Reviews passed"],
  ["perfect_quizzes", "Perfect checks"], ["active_days", "Active days"],
];

export async function render(main) {
  const [p, achievements, ledger] = await Promise.all([
    get("/profile"), get("/achievements"), get("/xp?limit=30")]);
  const earned = achievements.filter((a) => a.earned_at);
  const open = achievements.filter((a) => !a.earned_at);

  main.innerHTML = `
    <h1 class="sr-only">Profile</h1>
    <section class="idcard">
      <div>
        <form id="callsign" class="callsign">
          <label for="cs" class="muted small">Callsign</label>
          <input id="cs" value="${esc(p.callsign)}" maxlength="32" required>
          <button class="btn ghost" type="submit">Save</button>
          <span id="cs-msg" class="muted small" role="status"></span>
        </form>
        <p class="rankline"><span class="lvl">Level ${p.level}</span> ${esc(p.rank)}</p>
        ${xpBar(p)}
        <p class="muted small">${p.xp} XP total, ${p.next_level_xp - p.xp} XP to level ${p.level + 1}</p>
      </div>
      <dl class="stats">
        <div><dt>Current streak</dt><dd>${p.streak.current}</dd></div>
        <div><dt>Best streak</dt><dd>${p.streak.best}</dd></div>
        ${STATS.map(([k, label]) => `<div><dt>${label}</dt><dd>${p.stats[k]}</dd></div>`).join("")}
      </dl>
    </section>
    <p class="muted">${esc(streakText(p.streak))} Up to ${p.streak.rest_days} missed days in a row count as rest and never break a streak.</p>

    <h2>Achievements <span class="muted small">${earned.length} of ${achievements.length}</span></h2>
    ${achievements.length ? `<ul class="badges">${[...earned, ...open].map(badge).join("")}</ul>`
      : `<p class="muted">No achievements are defined yet. Add them in <code>content/achievements.yaml</code>.</p>`}

    <h2>XP history</h2>
    ${ledger.length ? `<ul class="rows panel ledger">${ledger.map((e) => `<li><div class="row-head">
        <span>${esc(e.label)}</span>
        <span><span class="muted small">${esc(e.created_at.slice(0, 10))}</span>
        <span class="xp-amt">+${e.amount} XP</span></span></div></li>`).join("")}</ul>`
      : `<p class="muted">Complete a lesson to earn your first XP.</p>`}`;

  const form = main.querySelector("#callsign");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = main.querySelector("#cs-msg");
    try {
      const r = await patch("/profile", { callsign: form.querySelector("#cs").value });
      form.querySelector("#cs").value = r.callsign;
      msg.textContent = "Saved.";
    } catch (err) {
      msg.textContent = err.status === 422 ? "Use 1 to 32 characters." : `Couldn't save: ${err.message}`;
    }
  });
}

function badge(a) {
  const done = !!a.earned_at;
  const pctDone = Math.round((a.current / a.target) * 100);
  return `<li class="badge ${done ? "earned" : ""}">
    <span class="t">${esc(a.title)}</span>
    <span class="d">${esc(a.description)}</span>
    <span class="f">${done ? `Earned ${esc(a.earned_at.slice(0, 10))}, +${a.xp} XP`
      : `${a.current} / ${a.target}, +${a.xp} XP`}</span>
    ${done ? "" : `<span class="mini" aria-hidden="true"><b style="width:${pctDone}%"></b></span>`}
  </li>`;
}
