BEGIN;
CREATE TABLE IF NOT EXISTS jobs (
  job_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  department TEXT
);
CREATE TABLE IF NOT EXISTS candidates (
  candidate_id TEXT PRIMARY KEY,
  full_name TEXT,
  email TEXT,
  headline TEXT,
  skills TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS applications (
  application_id INTEGER PRIMARY KEY AUTOINCREMENT,
  candidate_id TEXT NOT NULL,
  job_id TEXT NOT NULL,
  applied_at TEXT NOT NULL,
  stage TEXT NOT NULL,
  UNIQUE(candidate_id, job_id),
  FOREIGN KEY(candidate_id) REFERENCES candidates(candidate_id),
  FOREIGN KEY(job_id) REFERENCES jobs(job_id)
);

INSERT OR REPLACE INTO jobs (job_id, title, department) VALUES
  ('JOB-001', 'Senior Backend Engineer', 'Engineering');

INSERT OR REPLACE INTO candidates (candidate_id, full_name, email, headline, skills)
VALUES
  ('CAND-001', 'Alex Rivera', 'alex@example.com', 'Staff Engineer',
    '["Python","PostgreSQL","Kubernetes","Kafka"]'),
  ('CAND-002', 'Jamie Chen', 'jamie@example.com', 'Backend Developer',
    '["Go","PostgreSQL","AWS","Terraform"]');

INSERT INTO applications (candidate_id, job_id, applied_at, stage) VALUES
  ('CAND-001', 'JOB-001', '2025-03-02', 'SCREEN'),
  ('CAND-002', 'JOB-001', '2025-03-04', 'REVIEW');

COMMIT;
