// Lesson reader + knowledge check. Grading happens on the server; the page
// never sees correct answers until a submission comes back.
import { get, post } from "../api.js";
import { esc, meter, diffTag, when, lessonLink, pct } from "../ui.js";

export async function render(main, lessonId) {
  const l = await get(`/lessons/${encodeURIComponent(lessonId)}`);
  if (l.locked) return renderLocked(main, l);
  post(`/lessons/${encodeURIComponent(lessonId)}/start`).catch(() => {}); // records the visit

  main.innerHTML = `
    <p class="crumbs"><a href="#/topic/${encodeURIComponent(l.topic_id)}">Back to topic</a></p>
    <div class="reader">
      <article>
        <h1>${esc(l.title)}</h1>
        <div class="meta">${diffTag(l.difficulty)} <span>${l.duration_min} min</span>
          <span id="mastery">${meter(l.mastery, null)}</span> ${statusNote(l)}</div>
        ${l.objectives.length ? `<ul class="objectives">${l.objectives.map((o) => `<li>${esc(o)}</li>`).join("")}</ul>` : ""}
        <div class="prose">${l.html}</div>
        <section class="quiz" id="check" aria-labelledby="check-title">
          <h2 id="check-title">Knowledge check</h2>
          <div id="quiz"></div>
        </section>
        <div id="after"></div>
      </article>
      <nav class="toc" aria-label="On this page">${toc(l.toc)}</nav>
    </div>`;

  const box = main.querySelector("#quiz");
  if (l.quiz.length) renderQuiz(main, box, l);
  else renderManual(main, box, l);
  if (l.status === "completed") main.querySelector("#after").innerHTML = nextLink(l);
}

function statusNote(l) {
  if (l.review?.due) return `<span style="color:var(--signal)">Review due: retake the check below</span>`;
  if (l.status === "completed") return `<span>Completed${l.review ? `, next review ${when(l.review.due_at)}` : ""}</span>`;
  return "";
}

function toc(tokens) {
  const flat = (ts) => ts.flatMap((t) => [t, ...flat(t.children || [])]);
  const items = flat(tokens || []).filter((t) => t.level <= 3);
  if (!items.length) return "";
  const top = Math.min(...items.map((t) => t.level));
  return `<p class="muted small" style="margin:0 0 8px">On this page</p>` +
    items.map((t) => `<a href="#" data-anchor="${esc(t.id)}" style="padding-left:${(t.level - top) * 12 + 12}px">${esc(t.name)}</a>`).join("") +
    `<a href="#" data-anchor="check">Knowledge check</a>`;
}

function renderLocked(main, l) {
  const titles = l.prerequisite_titles;
  main.innerHTML = `
    <p class="crumbs"><a href="#/topic/${encodeURIComponent(l.topic_id)}">Back to topic</a></p>
    <h1>${esc(l.title)}</h1>
    <div class="panel locked-box">
      <p>This lesson unlocks when you complete:</p>
      <ul>${l.missing.map((id) => `<li>${lessonLink(id, titles[id] || id)}</li>`).join("")}</ul>
      <p class="muted small">A lesson with a knowledge check completes when you score ${pct(l.pass_score)} or more.</p>
    </div>`;
}

function renderQuiz(main, box, l) {
  box.innerHTML = `
    <p class="muted">Score ${pct(l.pass_score)} or more to complete this lesson. You can retake it any time.</p>
    <form id="qform">${l.quiz.map((q, qi) => `
      <fieldset class="q" data-q="${esc(q.id)}">
        <legend>${qi + 1}. ${esc(q.q)}</legend>
        ${q.options.map((o, oi) => `<label><input type="radio" name="${esc(q.id)}" value="${oi}"> <span>${esc(o)}</span></label>`).join("")}
        <div class="explain" hidden></div>
      </fieldset>`).join("")}
      <div id="qresult"></div>
      <button class="btn" type="submit">Check answers</button>
    </form>`;

  const form = box.querySelector("#qform");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const answers = {};
    for (const q of l.quiz) {
      const picked = form.querySelector(`input[name="${CSS.escape(q.id)}"]:checked`);
      if (picked) answers[q.id] = Number(picked.value);
    }
    const unanswered = l.quiz.length - Object.keys(answers).length;
    if (unanswered && !confirm(`${unanswered} question${unanswered > 1 ? "s are" : " is"} unanswered and will count as wrong. Check anyway?`)) return;
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      const r = await post(`/lessons/${encodeURIComponent(l.id)}/quiz`, { answers });
      showResult(main, form, l, r);
    } catch (err) {
      form.querySelector("#qresult").innerHTML = `<p style="color:var(--bad)">Couldn't check answers: ${esc(err.message)}</p>`;
    } finally {
      btn.disabled = false;
      btn.textContent = "Retake check";
    }
  });
}

function showResult(main, form, l, r) {
  for (const res of r.results) {
    const fs = form.querySelector(`[data-q="${CSS.escape(res.id)}"]`);
    fs.querySelectorAll("label").forEach((lab, i) => {
      lab.classList.toggle("right", i === res.answer);
      lab.classList.toggle("wrong", i === res.chosen && !res.correct);
    });
    const ex = fs.querySelector(".explain");
    ex.hidden = false;
    ex.innerHTML = `<strong>${res.correct ? "Correct." : res.chosen == null ? "Not answered." : "Not quite."}</strong> ${esc(res.explain)}`;
  }
  let msg;
  if (r.completed_now) msg = `Lesson completed. First review ${when(r.review.due_at)}.`;
  else if (r.is_review && r.review) msg = r.passed
    ? `Review recorded. Next review ${when(r.review.due_at)}.`
    : `Below ${pct(r.pass_score)}, so this lesson comes back for review ${when(r.review.due_at)}.`;
  else if (r.is_review) msg = "Practice recorded. The review schedule only moves when a review is due.";
  else msg = `You need ${pct(r.pass_score)} to complete this lesson. Read the explanations, then retake it.`;
  form.querySelector("#qresult").innerHTML = `<div class="panel result ${r.passed ? "pass" : ""}">
    <p style="margin:0"><strong>${r.correct} of ${r.total} correct (${pct(r.score)}).</strong> ${esc(msg)}</p>
    ${rewardsNote(r.rewards)}</div>`;
  main.querySelector("#mastery").innerHTML = meter(r.mastery, null);
  if (r.status === "completed") main.querySelector("#after").innerHTML = nextLink(l);
}

// What this action earned. Nothing is shown when nothing was earned.
function rewardsNote(rw) {
  if (!rw || !rw.xp_gained) return "";
  const lines = rw.entries.map((e) => `<li><span class="xp-amt">+${e.amount} XP</span> ${esc(e.label)}</li>`).join("");
  const up = rw.level_after > rw.level_before
    ? `<p class="levelup">Level ${rw.level_after} reached. Rank: ${esc(rw.rank_after)}.</p>` : "";
  return `<ul class="rewards">${lines}</ul>${up}`;
}

function renderManual(main, box, l) {
  if (l.status === "completed") {
    box.innerHTML = `<p class="muted">This lesson has no knowledge check. It's marked complete.</p>`;
    return;
  }
  box.innerHTML = `<p class="muted">This lesson has no knowledge check. Mark it complete when you've worked through it.</p>
    <button class="btn" id="done">Mark complete</button>`;
  box.querySelector("#done").addEventListener("click", async (e) => {
    e.target.disabled = true;
    const r = await post(`/lessons/${encodeURIComponent(l.id)}/complete`);
    box.innerHTML = `<div class="panel result pass"><p style="margin:0">Marked complete.</p>${rewardsNote(r.rewards)}</div>`;
    main.querySelector("#mastery").innerHTML = meter(r.mastery, null);
    main.querySelector("#after").innerHTML = nextLink(l);
  });
}

function nextLink(l) {
  if (!l.next_lesson) return `<p style="margin-top:2rem"><a class="btn ghost" href="#/">Back to Today</a></p>`;
  return `<p style="margin-top:2rem"><a class="btn" href="#/lesson/${encodeURIComponent(l.next_lesson)}">Next: ${esc(l.next_title || l.next_lesson)}</a></p>`;
}

// Hash routing owns '#', so table-of-contents links scroll instead of navigating.
document.addEventListener("click", (e) => {
  const a = e.target.closest("a[data-anchor]");
  if (!a) return;
  e.preventDefault();
  document.getElementById(a.dataset.anchor)?.scrollIntoView({ block: "start" });
});
