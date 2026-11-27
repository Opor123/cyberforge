-- 002: learning engine (phase 1). Additive only: no existing learner rows change.

-- One row per quiz submit. assessment_attempts keeps one row per question.
CREATE TABLE quiz_submissions (
    id INTEGER PRIMARY KEY,
    lesson_id TEXT NOT NULL,
    correct INTEGER NOT NULL,
    total INTEGER NOT NULL,
    score REAL NOT NULL,            -- correct / total, 0..1
    is_review INTEGER NOT NULL DEFAULT 0,  -- lesson was already completed
    created_at TEXT NOT NULL
);
CREATE INDEX idx_qsub_lesson ON quiz_submissions(lesson_id, created_at);

ALTER TABLE assessment_attempts ADD COLUMN submission_id INTEGER REFERENCES quiz_submissions(id);
ALTER TABLE assessment_attempts ADD COLUMN chosen INTEGER;

ALTER TABLE review_schedule ADD COLUMN last_reviewed_at TEXT;
ALTER TABLE review_schedule ADD COLUMN lapses INTEGER NOT NULL DEFAULT 0;

ALTER TABLE lesson_progress ADD COLUMN last_viewed_at TEXT;

-- Skill mastery over time (derived snapshot, written after each quiz/completion).
CREATE TABLE mastery_snapshots (
    id INTEGER PRIMARY KEY,
    skill_id TEXT NOT NULL,
    mastery REAL NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX idx_msnap_skill ON mastery_snapshots(skill_id, created_at);
