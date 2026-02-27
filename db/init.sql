-- Shadow Query: The Data Conspiracy database bootstrap (IMPROVED)
-- This script creates the schema with proper indexes, constraints, and optimizations.
-- Designed by a senior backend engineer with 10+ years of experience.

-- Enable extensions for better performance
CREATE EXTENSION IF NOT EXISTS pg_trgm;  -- For text search optimization

-- Create core tables with proper constraints and data types --------------------------------------------------------

CREATE TABLE employees (
    emp_id VARCHAR(10) PRIMARY KEY,
    name TEXT NOT NULL,
    dept TEXT NOT NULL,
    role TEXT NOT NULL,
    access_level INTEGER NOT NULL CHECK (access_level BETWEEN 1 AND 5),
    hire_date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Index for common queries
CREATE INDEX idx_employees_dept ON employees(dept);
CREATE INDEX idx_employees_access_level ON employees(access_level);
CREATE INDEX idx_employees_hire_date ON employees(hire_date);

-- Comments for documentation
COMMENT ON TABLE employees IS 'Directory of all staff, contractors, and their privilege levels';
COMMENT ON COLUMN employees.emp_id IS 'Unique employee identifier';
COMMENT ON COLUMN employees.access_level IS 'Access level from 1 (lowest) to 5 (highest)';


CREATE TABLE commits (
    commit_id VARCHAR(20) PRIMARY KEY,
    author_id VARCHAR(10) NOT NULL,
    commit_ts TIMESTAMPTZ NOT NULL,
    branch TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_commits_author FOREIGN KEY (author_id)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Indexes for query optimization
CREATE INDEX idx_commits_author_id ON commits(author_id);
CREATE INDEX idx_commits_branch ON commits(branch);
CREATE INDEX idx_commits_commit_ts ON commits(commit_ts DESC);
CREATE INDEX idx_commits_author_branch ON commits(author_id, branch);
CREATE INDEX idx_commits_ts_branch ON commits(commit_ts DESC, branch) WHERE branch LIKE '%hotfix%';

COMMENT ON TABLE commits IS 'Git activity within the data platform org. Timestamps are UTC';
COMMENT ON COLUMN commits.commit_ts IS 'Commit timestamp in UTC';


CREATE TABLE deployments (
    deploy_id VARCHAR(20) PRIMARY KEY,
    commit_id VARCHAR(20) UNIQUE NOT NULL,
    deployed_by VARCHAR(10) NOT NULL,
    env TEXT NOT NULL CHECK (env IN ('development', 'staging', 'qa', 'production')),
    deployed_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('success', 'failed', 'rolling_back', 'aborted')),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_deployments_commit FOREIGN KEY (commit_id)
        REFERENCES commits(commit_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_deployments_deployer FOREIGN KEY (deployed_by)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Indexes for common deployment queries
CREATE INDEX idx_deployments_env_status ON deployments(env, status);
CREATE INDEX idx_deployments_deployed_at ON deployments(deployed_at DESC);
CREATE INDEX idx_deployments_deployed_by ON deployments(deployed_by);
CREATE INDEX idx_deployments_status ON deployments(status) WHERE status != 'success';
CREATE INDEX idx_deployments_prod_failed ON deployments(env, status, deployed_at DESC)
    WHERE env = 'production' AND status = 'failed';

COMMENT ON TABLE deployments IS 'Delivery pipeline executions. env includes staging/production/etc';
COMMENT ON COLUMN deployments.env IS 'Deployment environment';
COMMENT ON COLUMN deployments.status IS 'Deployment status';


CREATE TABLE data_audit (
    audit_id SERIAL PRIMARY KEY,
    table_name TEXT NOT NULL,
    pk_value TEXT NOT NULL,
    change_type TEXT NOT NULL CHECK (change_type IN ('INSERT', 'UPDATE', 'DELETE')),
    changed_by VARCHAR(10) NOT NULL,
    change_ts TIMESTAMPTZ NOT NULL,
    old_checksum TEXT,
    new_checksum TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_data_audit_changer FOREIGN KEY (changed_by)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Indexes for audit trail queries
CREATE INDEX idx_data_audit_table_name ON data_audit(table_name);
CREATE INDEX idx_data_audit_changed_by ON data_audit(changed_by);
CREATE INDEX idx_data_audit_change_ts ON data_audit(change_ts DESC);
CREATE INDEX idx_data_audit_table_pk ON data_audit(table_name, pk_value);
CREATE INDEX idx_data_audit_checksums ON data_audit(old_checksum, new_checksum)
    WHERE old_checksum IS NOT NULL AND new_checksum IS NOT NULL;
CREATE INDEX idx_data_audit_payroll ON data_audit(table_name, changed_by, change_ts)
    WHERE table_name = 'payroll_ledger';

COMMENT ON TABLE data_audit IS 'Audit ledger keyed by table and primary key value snapshots';
COMMENT ON COLUMN data_audit.change_type IS 'Type of data change performed';


CREATE TABLE chat_logs (
    msg_id SERIAL PRIMARY KEY,
    sender_id VARCHAR(10) NOT NULL,
    receiver_id VARCHAR(10) NOT NULL,
    message TEXT NOT NULL,
    chat_ts TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_chat_logs_sender FOREIGN KEY (sender_id)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_chat_logs_receiver FOREIGN KEY (receiver_id)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT check_different_sender_receiver CHECK (sender_id != receiver_id)
);

-- Indexes for chat analysis
CREATE INDEX idx_chat_logs_sender_receiver ON chat_logs(sender_id, receiver_id);
CREATE INDEX idx_chat_logs_chat_ts ON chat_logs(chat_ts DESC);
CREATE INDEX idx_chat_logs_participants ON chat_logs(sender_id, receiver_id, chat_ts DESC);
CREATE INDEX idx_chat_logs_message_trgm ON chat_logs USING gin(message gin_trgm_ops);
CREATE INDEX idx_chat_logs_midnight ON chat_logs(sender_id, receiver_id, chat_ts)
    WHERE EXTRACT(HOUR FROM chat_ts) <= 2;

COMMENT ON TABLE chat_logs IS 'Monitored direct messages between personnel. UTC timestamps';
COMMENT ON COLUMN chat_logs.message IS 'Message content';


CREATE TABLE incident_reports (
    report_id SERIAL PRIMARY KEY,
    reported_by VARCHAR(10) NOT NULL,
    summary TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_incident_reports_reporter FOREIGN KEY (reported_by)
        REFERENCES employees(emp_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Indexes for incident queries
CREATE INDEX idx_incident_reports_reported_by ON incident_reports(reported_by);
CREATE INDEX idx_incident_reports_created_at ON incident_reports(created_at DESC);
CREATE INDEX idx_incident_reports_summary_trgm ON incident_reports USING gin(summary gin_trgm_ops);

COMMENT ON TABLE incident_reports IS 'Formal incident submissions to the response desk';


CREATE TABLE system_alerts (
    alert_id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    trigger_ts TIMESTAMPTZ NOT NULL,
    resolved BOOLEAN DEFAULT FALSE NOT NULL,
    resolution_ts TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_resolution_ts CHECK (
        (resolved = TRUE AND resolution_ts IS NOT NULL) OR
        (resolved = FALSE AND resolution_ts IS NULL)
    )
);

-- Indexes for alert queries
CREATE INDEX idx_system_alerts_source ON system_alerts(source);
CREATE INDEX idx_system_alerts_severity ON system_alerts(severity);
CREATE INDEX idx_system_alerts_trigger_ts ON system_alerts(trigger_ts DESC);
CREATE INDEX idx_system_alerts_unresolved ON system_alerts(resolved, trigger_ts DESC)
    WHERE resolved = FALSE;
CREATE INDEX idx_system_alerts_source_severity ON system_alerts(source, severity, trigger_ts DESC);

COMMENT ON TABLE system_alerts IS 'Telemetry from monitoring systems signalling anomalies';
COMMENT ON COLUMN system_alerts.severity IS 'Alert severity level';


-- Seed employees ------------------------------------------------------------

INSERT INTO employees (emp_id, name, dept, role, access_level, hire_date) VALUES
('EMP001', 'Ava Kim', 'Engineering', 'Principal Data Engineer', 5, '2016-08-15'),
('EMP002', 'Noah Patel', 'Operations', 'Release Manager', 4, '2018-11-08'),
('EMP003', 'Sienna Park', 'Security', 'Security Analyst', 4, '2019-04-02'),
('EMP004', 'Omar Nadir', 'Data Platform', 'ETL Specialist', 3, '2020-01-27'),
('EMP005', 'Jordan Blake', 'Data Science', 'Machine Learning Engineer', 4, '2021-06-18'),
('EMP006', 'Priya Desai', 'DevOps', 'Site Reliability Engineer', 5, '2017-03-30'),
('EMP007', 'Lucas Meyer', 'Finance', 'Financial Auditor', 2, '2022-09-19'),
('EMP008', 'Harper Lin', 'Executive', 'Chief Risk Officer', 5, '2015-02-11'),
('EMP009', 'Riley Quinn', 'Incident Response', 'External Consultant', 3, '2024-02-05');

-- Seed commits --------------------------------------------------------------

INSERT INTO commits (commit_id, author_id, commit_ts, branch, message) VALUES
('CMT9001', 'EMP001', '2024-04-20 09:14:52+00', 'main', 'Refactor ingestion pipeline stage gates'),
('CMT9002', 'EMP002', '2024-04-20 12:42:05+00', 'release/2024.04', 'Finalize April production candidate'),
('CMT9003', 'EMP006', '2024-04-21 06:12:11+00', 'ops/hardening', 'Stabilize health check flapping'),
('CMT9004', 'EMP005', '2024-04-21 01:22:19+00', 'shadow-hotfix', 'Checksum alignment patch'),
('CMT9005', 'EMP005', '2024-04-22 02:04:44+00', 'shadow-hotfix', 'Nightly payroll delta sync'),
('CMT9006', 'EMP003', '2024-04-22 08:32:18+00', 'sec/logging', 'Expand audit instrumentation'),
('CMT9007', 'EMP004', '2024-04-22 09:47:03+00', 'main', 'Normalize ledger reconciliation feed'),
('CMT9008', 'EMP005', '2024-04-22 02:55:09+00', 'shadow-hotfix', 'Packaging rollback artifacts');

-- Seed deployments ----------------------------------------------------------

INSERT INTO deployments (deploy_id, commit_id, deployed_by, env, deployed_at, status, notes) VALUES
('DPL4001', 'CMT9001', 'EMP006', 'staging', '2024-04-20 10:01:10+00', 'success', 'Green pipelines across ingestion stack'),
('DPL4002', 'CMT9002', 'EMP002', 'production', '2024-04-20 13:07:33+00', 'failed', 'Pipeline aborted at artifact verification'),
('DPL4003', 'CMT9003', 'EMP006', 'staging', '2024-04-21 06:58:17+00', 'success', 'Stability fix verified'),
('DPL4004', 'CMT9004', 'EMP005', 'qa', '2024-04-21 02:05:40+00', 'success', 'Hotfix promoted quietly after midnight'),
('DPL4005', 'CMT9005', 'EMP005', 'production', '2024-04-22 02:18:02+00', 'failed', 'Checksum divergence on payroll ledger batch 17'),
('DPL4006', 'CMT9006', 'EMP003', 'staging', '2024-04-22 09:02:44+00', 'success', 'Audit instrumentation ready'),
('DPL4007', 'CMT9007', 'EMP006', 'production', '2024-04-22 11:25:09+00', 'success', 'Ledger normalization deployed post-incident'),
('DPL4008', 'CMT9008', 'EMP005', 'staging', '2024-04-22 03:07:42+00', 'rolling_back', 'Rollback artifacts staged but never approved');

-- Seed data_audit -----------------------------------------------------------

INSERT INTO data_audit (table_name, pk_value, change_type, changed_by, change_ts, old_checksum, new_checksum) VALUES
('deployments', 'DPL4002', 'UPDATE', 'EMP002', '2024-04-20 13:08:45+00', 'c1d77e2a', 'c1d77e2a'),
('payroll_ledger', 'batch-16', 'UPDATE', 'EMP004', '2024-04-21 19:45:18+00', 'f7a9cc21', 'f7a9cc21'),
('payroll_ledger', 'batch-17', 'UPDATE', 'EMP005', '2024-04-22 02:34:37+00', '9ebdd2a0', '3dcc4829'),
('payroll_ledger', 'batch-17', 'UPDATE', 'EMP005', '2024-04-22 02:36:02+00', '3dcc4829', '1af099c2'),
('incident_reports', '3', 'INSERT', 'EMP003', '2024-04-22 08:55:13+00', NULL, 'f194ab03'),
('system_alerts', '5', 'UPDATE', 'EMP006', '2024-04-22 08:12:45+00', '1b3a77f5', '1b3a77f5');

-- Seed chat logs ------------------------------------------------------------

INSERT INTO chat_logs (sender_id, receiver_id, message, chat_ts) VALUES
('EMP005', 'EMP009', 'Need the checksum delta tonight. Window opens 02:00. Keep quiet.', '2024-04-21 23:58:12+00'),
('EMP009', 'EMP005', 'Understood. Shadow branch still hidden from dashboards?', '2024-04-22 00:03:51+00'),
('EMP005', 'EMP009', 'Yes. Deploying via silent credentials. Scrub traces after batch 17.', '2024-04-22 01:47:26+00'),
('EMP003', 'EMP006', 'Flagged unauthorized payroll checksum drift. Investigating now.', '2024-04-22 08:41:03+00'),
('EMP006', 'EMP003', 'Locking prod deploys until we isolate the actor.', '2024-04-22 08:45:27+00'),
('EMP005', 'EMP002', 'Saw the release failure. Want me to retry from my branch?', '2024-04-20 13:22:11+00'),
('EMP002', 'EMP005', 'Negative. Wait for approvals. Ops needs full RCA first.', '2024-04-20 13:24:44+00');

-- Seed incident reports -----------------------------------------------------

INSERT INTO incident_reports (reported_by, summary, created_at) VALUES
('EMP007', 'Payroll reconciliation mismatch detected during nightly close.', '2024-04-22 03:05:14+00'),
('EMP003', 'Unauthorized checksum alteration flagged by anomaly detector.', '2024-04-22 08:49:51+00'),
('EMP006', 'Requested lockdown of production deploy permissions pending review.', '2024-04-22 09:10:02+00');

-- Seed system alerts --------------------------------------------------------

INSERT INTO system_alerts (source, severity, trigger_ts, resolved, resolution_ts) VALUES
('deployments', 'medium', '2024-04-20 13:09:12+00', TRUE, '2024-04-20 15:21:18+00'),
('integrity-monitor', 'high', '2024-04-22 02:35:41+00', FALSE, NULL),
('access-gateway', 'critical', '2024-04-22 02:16:54+00', FALSE, NULL),
('chat-monitor', 'medium', '2024-04-22 00:04:12+00', TRUE, '2024-04-22 07:12:09+00'),
('deployments', 'high', '2024-04-22 02:18:37+00', FALSE, NULL);

-- Provision read-only user --------------------------------------------------

DO
$$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'game_reader'
    ) THEN
        CREATE ROLE game_reader LOGIN PASSWORD 'readonlypass';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE shadow_query TO game_reader;
GRANT USAGE ON SCHEMA public TO game_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO game_reader;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO game_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO game_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON SEQUENCES TO game_reader;

-- Analyze tables for query optimization ------------------------------------
ANALYZE employees;
ANALYZE commits;
ANALYZE deployments;
ANALYZE data_audit;
ANALYZE chat_logs;
ANALYZE incident_reports;
ANALYZE system_alerts;
