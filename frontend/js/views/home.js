// Today: the single recommended next step, other suggestions, reviews, topic mastery.
import { get } from "../api.js";
import { esc, meter, diffTag, when, lessonLink, xpBar, streakText, pct } from "../ui.js";

const ACTION = { review_due: "Start review", in_progress: "Continue lesson", weak: "Revisit lesson", next: "Open lesson" };

export async function render(main) {
  const [recs, reviews, progress, profile, activity] = await Promise.all([
    get("/recommendations?limit=6"), get("/reviews"), get("/progress"),
    get("/profile"), get("/activity?limit=8")]);

  if (!progress.lessons_total) {
    main.innerHTML = `<h1>Today</h1><div class="panel empty">
      <p>No lessons are loaded yet. Add topics under <code>content/topics/</code> and restart the server.</p></div>`;
    return;
  }

  const [top, ...rest] = recs;
  const due = reviews.due.length;
  main.innerHTML = `
    <h1>Today</h1>
    <p class="lede">${progress.completed} of ${progress.lessons_total} lessons completed.
      ${due ? `${due} review${due > 1 ? "s" : ""} due.` : "No reviews due."}</p>
    ${operator(profile)}
    ${top ? upNext(top) : `<div class="panel empty"><p>Everything unlocked is complete and no reviews are due. Nice work.</p></div>`}
    <div class="grid-2" style="margin-top:24px">
      <section class="panel">
        <h2 style="margin-top:0">Also suggested</h2>
        ${rest.length ? `<ul class="rows">${rest.map(suggestion).join("")}</ul>`
          : `<p class="muted">Nothing else right now.</p>`}
      </section>
      <section class="panel">
        <h2 style="margin-top:0">Reviews</h2>
        ${reviewList(reviews)}
      </section>
    </div>
    <div class="grid-2" style="margin-top:24px">
      <section class="panel">
        <h2 style="margin-top:0">Topic mastery</h2>
        <ul class="rows">${progress.topics.map(topicRow).join("")}</ul>
      </section>
      <section class="panel">
        <h2 style="margin-top:0">Recent activity</h2>
        ${activity.length ? `<ul class="rows">${activity.map(activityRow).join("")}</ul>`
          : `<p class="muted">Your completed lessons, checks and achievements will show up here.</p>`}
      </section>
    </div>`;
}

// Level, rank and streak in one quiet line above the main recommendation.
function operator(p) {
  return `<a class="operator" href="#/profile" aria-label="Open profile">
    <span class="lvl">Level ${p.level}</span>
    <span class="rank">${esc(p.rank)}</span>
    <span class="xpwrap">${xpBar(p)}<span class="muted small">${p.into_level} / ${p.level_span} XP to level ${p.level + 1}</span></span>
    <span class="streak small">${esc(streakText(p.streak))}</span></a>`;
}

const ACTIVITY = {
  quiz: (a) => `${a.passed ? "Passed" : "Tried"} the check in ${lessonLink(a.ref_id, a.title)} (${pct(a.score)})`,
  review: (a) => `Reviewed ${lessonLink(a.ref_id, a.title)} (${pct(a.score)})`,
  completed: (a) => `Completed ${lessonLink(a.ref_id, a.title)}`,
  achievement: (a) => `Earned <a href="#/profile">${esc(a.title)}</a>`,
};
const activityRow = (a) => `<li><div class="row-head"><span>${ACTIVITY[a.kind](a)}</span>
  <span class="muted small" style="white-space:nowrap">${ago(a.at)}</span></div></li>`;

function ago(stamp) {
  const mins = Math.round((Date.now() - new Date(stamp.replace(" ", "T") + "Z")) / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins} min ago`;
  if (mins < 1440) return `${Math.round(mins / 60)} h ago`;
  const d = Math.round(mins / 1440);
  return d === 1 ? "yesterday" : `${d} days ago`;
}

function upNext(r) {
  return `<section class="panel upnext" aria-labelledby="upnext-title">
    <p class="muted small" style="margin:0 0 6px">Up next</p>
    <h2 id="upnext-title">${esc(r.title)}</h2>
    <p class="reason">${esc(r.reason)}</p>
    <a class="btn" href="#/lesson/${encodeURIComponent(r.lesson_id)}">${ACTION[r.reason_code] || "Open lesson"}</a>
    <span style="margin-left:12px">${diffTag(r.difficulty)}</span>
  </section>`;
}

const suggestion = (r) => `<li>
  <div class="row-head">${lessonLink(r.lesson_id, r.title)} ${diffTag(r.difficulty)}</div>
  <p class="reason">${esc(r.reason)}</p></li>`;

function reviewList({ due, upcoming }) {
  const row = (r) => `<li class="review"><div class="row-head">${lessonLink(r.lesson_id, r.title)}
    <span class="when">${when(r.due_at)}</span></div>
    <p class="reason">${esc(r.topic_title)}${r.last_score != null ? `, last score ${Math.round(r.last_score * 100)}%` : ""}</p></li>`;
  if (!due.length && !upcoming.length) {
    return `<p class="muted">Pass a lesson quiz and it will come back here for review, spaced out so it sticks.</p>`;
  }
  return `<ul class="rows">${due.map(row).join("")}${upcoming.slice(0, 4).map(row).join("")}</ul>`;
}

const topicRow = (t) => `<li class="topic-row">
  <a href="#/topic/${encodeURIComponent(t.id)}">${esc(t.title)}</a>
  <span class="muted small hide-sm">${t.completed}/${t.lessons} lessons</span>
  ${meter(t.mastery, t.band)}</li>`;
