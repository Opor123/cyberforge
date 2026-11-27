-- 001: initial schema.
-- Content tables (topics, sections, lessons, skills, missions) are rebuilt from
-- content/ files on startup. Learner tables are NEVER touched by the loader.

-- ---------- content (derived from files) ----------
CREATE TABLE topics (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    track TEXT NOT NULL,            -- foundations | offensive | ai
    position INTEGER NOT NULL,
    summary TEXT NOT NULL DEFAULT ''
);

CREATE TABLE sections (
    id TEXT PRIMARY KEY,            -- "<topic>/<section>"
    topic_id TEXT NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    position INTEGER NOT NULL
);

CREATE TABLE lessons (
    id TEXT PRIMARY KEY,
    topic_id TEXT NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    section_id TEXT NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    difficulty TEXT NOT NULL,       -- beginner | intermediate | advanced | expert
    duration_min INTEGER NOT NULL,
    position INTEGER NOT NULL,
    objectives TEXT NOT NULL,       -- JSON list
    quiz TEXT NOT NULL,             -- JSON list of questions
    next_lesson TEXT,
    body_md TEXT NOT NULL,
    source_path TEXT NOT NULL
);
CREATE INDEX idx_lessons_topic ON lessons(topic_id, position);

CREATE TABLE lesson_prereqs (
    lesson_id TEXT NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    requires_id TEXT NOT NULL,
    PRIMARY KEY (lesson_id, requires_id)
);

CREATE TABLE skills (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    topic_id TEXT
);

CREATE TABLE skill_prereqs (
    skill_id TEXT NOT NULL,
    requires_id TEXT NOT NULL,
    PRIMARY KEY (skill_id, requires_id)
);

CREATE TABLE lesson_skills (
    lesson_id TEXT NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    skill_id TEXT NOT NULL,
    weight REAL NOT NULL DEFAULT 1.0,
    PRIMARY KEY (lesson_id, skill_id)
);

CREATE TABLE missions (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    xp INTEGER NOT NULL,
    spec TEXT NOT NULL,             -- full JSON mission definition (answers hashed)
    source_path TEXT NOT NULL
);

-- Full-text index over lessons, notes and glossary (search + AI context).
CREATE VIRTUAL TABLE search_index USING fts5(
    kind, ref_id, title, body, tokenize = 'porter unicode61'
);

-- ---------- learner data (persistent, backed up) ----------
CREATE TABLE profile (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    callsign TEXT NOT NULL DEFAULT 'Operator',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO profile(id) VALUES (1);

CREATE TABLE lesson_progress (
    lesson_id TEXT PRIMARY KEY,
    status TEXT NOT NULL,           -- started | completed
    started_at TEXT DEFAULT CURRENT_TIMESTAMP,
    completed_at TEXT
);

CREATE TABLE assessment_attempts (
    id INTEGER PRIMARY KEY,
    lesson_id TEXT NOT NULL,
    question_id TEXT NOT NULL,
    correct INTEGER NOT NULL,
    hints_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_attempts_lesson ON assessment_attempts(lesson_id);

CREATE TABLE mission_attempts (
    id INTEGER PRIMARY KEY,
    mission_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    correct INTEGER NOT NULL,
    hints_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_mattempts ON mission_attempts(mission_id);

CREATE TABLE xp_transactions (
    id INTEGER PRIMARY KEY,
    amount INTEGER NOT NULL,
    reason TEXT NOT NULL,
    ref_id TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (reason, ref_id)         -- the same thing can't pay out twice
);

CREATE TABLE achievements_earned (
    achievement_id TEXT PRIMARY KEY,
    earned_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE review_schedule (
    lesson_id TEXT PRIMARY KEY,
    ease REAL NOT NULL DEFAULT 2.5,
    interval_days REAL NOT NULL DEFAULT 1,
    repetitions INTEGER NOT NULL DEFAULT 0,
    due_at TEXT NOT NULL
);

CREATE TABLE notes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body_md TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL DEFAULT 'note',   -- note | journal | discovery | glossary
    tags TEXT NOT NULL DEFAULT '[]',
    lesson_id TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE note_revisions (
    id INTEGER PRIMARY KEY,
    note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    body_md TEXT NOT NULL,
    saved_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bookmarks (
    kind TEXT NOT NULL,             -- lesson | mission | note
    ref_id TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kind, ref_id)
);

CREATE TABLE ai_conversations (
    id INTEGER PRIMARY KEY,
    mode TEXT NOT NULL,             -- teacher | investigator | coach | reviewer
    title TEXT NOT NULL DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ai_messages (
    id INTEGER PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES ai_conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL,             -- user | assistant
    content TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE activity_log (
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL,
    ref_id TEXT,
    detail TEXT NOT NULL DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_activity_time ON activity_log(created_at);
