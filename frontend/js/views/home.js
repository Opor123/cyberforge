// Today: the single recommended next step, other suggestions, reviews, topic mastery.
import { get } from "../api.js";
import { esc, meter, diffTag, when, lessonLink } from "../ui.js";

const ACTION = { review_due: "Start review", in_progress: "Continue lesson", weak: "Revisit lesson", next: "Open lesson" };

export async function render(main) {
  const [recs, reviews, progress] = await Promise.all([
    get("/recommendations?limit=6"), get("/reviews"), get("/progress")]);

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
    <section class="panel" style="margin-top:24px">
      <h2 style="margin-top:0">Topic mastery</h2>
      <ul class="rows">${progress.topics.map(topicRow).join("")}</ul>
    </section>`;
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
