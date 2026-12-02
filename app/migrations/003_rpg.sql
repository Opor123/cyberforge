-- 003: RPG layer (phase 2). Additive only.

-- Was this submission a review that was due? Only due reviews earn review XP.
ALTER TABLE quiz_submissions ADD COLUMN was_due INTEGER NOT NULL DEFAULT 0;

-- Phase 1 didn't record this. Best estimate for old rows: a passed review
-- submission, at most one per lesson per day.
UPDATE quiz_submissions SET was_due = 1 WHERE id IN (
    SELECT MIN(id) FROM quiz_submissions
    WHERE is_review = 1 AND score >= 0.7
    GROUP BY lesson_id, substr(created_at, 1, 10));

-- Achievement definitions (content, rebuilt from content/achievements.yaml).
CREATE TABLE achievements (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    rule_type TEXT NOT NULL,
    rule_value TEXT NOT NULL,       -- threshold number, or a topic id
    xp INTEGER NOT NULL,
    position INTEGER NOT NULL
);

CREATE INDEX idx_xp_time ON xp_transactions(created_at);
