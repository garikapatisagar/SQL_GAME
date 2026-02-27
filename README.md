## Shadow Query: The Data Conspiracy

Shadow Query is an interactive SQL mystery experience that places you in the war room as a forensic data analyst. A silent saboteur weaponised a midnight deployment to corrupt payroll ledgers. Your only tools are read-only access to the PostgreSQL replica and the wits to compose incisive SQL.

### Narrative Flow
- **Level 1 – Deployment Fallout:** Trace the production failure that triggered the alarm bells.
- **Level 2 – Shadow Commits:** Unmask the branch and author pushing unauthorized code after hours.
- **Level 3 – Corrupted Ledger:** Prove who rewrote `payroll_ledger` batch-17 and how the checksum mutated.
- **Level 4 – Midnight Signals:** Surface the covert chat planning the sabotage.
- **Level 5 – Conspiracy Exposed:** Correlate deployments, commits, audits, and chats into a final indictment returning `suspect_id`, `event_ts`, and `method`, then submit via `/api/validate`.

Every successful query unlocks a fresh clue, guiding you deeper until you can name the saboteur, timestamp the breach, and describe the method.

### Stack
- **Backend:** FastAPI + psycopg2 with a read-only connection pool, layered game logic, and hardened query validation.
- **Database:** PostgreSQL 15 seeded with a narrative-rich schema (`employees`, `commits`, `deployments`, `data_audit`, `chat_logs`, `incident_reports`, `system_alerts`).
- **Frontend:** React + Vite with a neon terminal aesthetic and live clue tracking.
- **Orchestration:** Docker Compose spins up database, API, and UI services.

### Quick Start (Docker Compose)
```bash
docker compose up --build
```
The stack exposes:
- React UI → http://localhost:5173
- FastAPI backend → http://localhost:8000/docs (for interactive API docs)
- PostgreSQL database → localhost:5432 (credentials in `docker-compose.yml`)

When the containers settle, load the UI and begin querying. Each response will show unlocked clues and the next objective.

### Manual Development Setup
1. **Database** – Run PostgreSQL 15 locally and execute `db/init.sql`. Ensure the read-only role `game_reader` is provisioned with password `readonlypass`.
2. **Backend**
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
3. **Frontend**
   ```bash
   cd frontend
   npm install
   npm run dev -- --host
   ```
   Set `VITE_API_BASE_URL=http://localhost:8000` if you want to target a custom backend.

### Gameplay Tips
- The API only allows **single SELECT statements**. CTEs, complex joins, window functions, regex, and aggregations are encouraged; mutating statements are blocked.
- Result sets are capped at 100 rows to keep the investigation sharp.
- Use `/api/hints` (via the UI button) when you need a nudge toward the next investigative angle.
- For the final report, craft a query that aliases the columns as `suspect_id`, `event_ts`, and `method`. Blend evidence across `deployments`, `commits`, `data_audit`, and `chat_logs`. Mentioning the shadow hotfix and checksum tampering in `method` will satisfy validation.

### API Overview
- `GET /api/start` – Opens a new session, returns the case brief and schema summary.
- `POST /api/query` – Executes a validated read-only query, returns rows plus any newly unlocked clues.
- `POST /api/hints` – Provides the next narrative hint (or a specific level when requested).
- `POST /api/validate` – Checks your final indictment query and confirms the saboteur.

### Frontend Highlights
- Dark neon UI inspired by the classic terminal detective vibe.
- Dedicated clue panel that grows as you succeed.
- JSON result viewer to inspect row-level evidence quickly.

### Extending the Case
- Add new tables or extend seed data in `db/init.sql` with additional narrative arcs.
- Introduce timed challenges or scoring by tracking `query_log` within the `SessionState`.
- Harden validation further by analysing the AST of submitted queries or by sandboxing within PostgreSQL.

Sharpen your SQL instincts and unravel the sabotage. Welcome to Shadow Query.

