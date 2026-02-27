import React, { useEffect, useMemo, useState } from "react";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8000";

const DEFAULT_QUERY = `-- Level 1: find the failed production deployment
SELECT deploy_id, commit_id, env, status, deployed_at, notes
FROM deployments
WHERE env = 'production'
ORDER BY deployed_at DESC;
`;

function App() {
  const [sessionId, setSessionId] = useState("");
  const [caseBrief, setCaseBrief] = useState("");
  const [schema, setSchema] = useState([]);
  const [levelOverview, setLevelOverview] = useState([]);
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [results, setResults] = useState(null);
  const [clues, setClues] = useState([]);
  const [hint, setHint] = useState(null);
  const [status, setStatus] = useState("Requesting case file...");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [finalMessage, setFinalMessage] = useState("");
  const [finalResult, setFinalResult] = useState(null);

  useEffect(() => {
    startSession();
  }, []);

  const startSession = async () => {
    setLoading(true);
    setError("");
    setFinalMessage("");
    setFinalResult(null);
    try {
      const response = await fetch(`${API_BASE}/api/start`);
      if (!response.ok) {
        throw new Error("Failed to bootstrap the investigation.");
      }
      const data = await response.json();
      setSessionId(data.sessionId);
      setCaseBrief(data.caseBrief);
      setSchema(data.schema ?? []);
      setLevelOverview(data.levelOverview ?? []);
      setClues([]);
      setResults(null);
      setHint(null);
      setStatus(data.message ?? "Case file loaded.");
    } catch (err) {
      console.error(err);
      setError(err.message || "Unable to contact the backend.");
      setStatus("Could not initialize the case.");
    } finally {
      setLoading(false);
    }
  };

  const mergeClues = (incoming = []) => {
    if (!incoming.length) return;
    setClues((prev) => {
      const map = new Map(prev.map((entry) => [entry.id, entry]));
      incoming.forEach((entry) => {
        map.set(entry.id, entry);
      });
      return Array.from(map.values()).sort((a, b) => a.id - b.id);
    });
  };

  const runQuery = async () => {
    if (!sessionId) {
      setError("Session not ready yet. Wait for the case file.");
      return;
    }
    if (!query.trim()) {
      setError("Enter a SELECT statement before running.");
      return;
    }

    setLoading(true);
    setError("");
    setFinalMessage("");
    setFinalResult(null);
    setStatus("Running query...");

    try {
      const response = await fetch(`${API_BASE}/api/query`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          sessionId,
          query,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Query rejected.");
      }
      setResults(data);
      mergeClues(data.unlocked);
      if (data.nextObjective) {
        setHint(data.nextObjective);
      }
      setStatus(
        `Rows returned: ${data.rowCount}${
          data.truncated ? " (truncated to safeguard intel)" : ""
        }`
      );
    } catch (err) {
      console.error(err);
      setError(err.message || "Query failed.");
      setStatus("Query aborted.");
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (!sessionId) return;
    setError("");
    try {
      const response = await fetch(`${API_BASE}/api/hints`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ sessionId }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Unable to fetch hint.");
      }
      setHint(data.hint);
      setStatus("Hint retrieved.");
    } catch (err) {
      console.error(err);
      setError(err.message || "Hint unavailable.");
    }
  };

  const submitFinal = async () => {
    if (!sessionId) return;
    setLoading(true);
    setError("");
    setStatus("Validating final indictment...");
    try {
      const response = await fetch(`${API_BASE}/api/validate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ sessionId, query }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Validation failed.");
      }
      setFinalMessage(data.message);
      setFinalResult(data.result);
      setStatus("Conspiracy exposed.");
    } catch (err) {
      console.error(err);
      setError(err.message || "Validation failed.");
      setStatus("Indictment rejected.");
    } finally {
      setLoading(false);
    }
  };

  const progress = useMemo(() => results?.progress ?? [], [results]);
  const unlockedLevelIds = useMemo(() => clues.map((c) => c.id), [clues]);
  const readyForFinal = progress.includes(5) || unlockedLevelIds.includes(5);

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1>Shadow Query</h1>
          <span className="subtitle">The Data Conspiracy</span>
        </div>
        <div className="session-info">
          <span className="session-label">Session:</span>
          <code>{sessionId || "pending..."}</code>
        </div>
      </header>

      <main className="app-main">
        <section className="console-pane">
          <article className="intel-block case-brief">
            <h2>Case Brief</h2>
            <p>{caseBrief}</p>
          </article>

          <article className="intel-block schema">
            <h2>Schema</h2>
            <div className="schema-grid">
              {schema.map((table) => (
                <details key={table.table} open>
                  <summary>{table.table}</summary>
                  <p className="schema-notes">{table.notes}</p>
                  <code className="schema-columns">
                    {table.columns.join(", ")}
                  </code>
                </details>
              ))}
            </div>
          </article>

          <article className="intel-block query-runner">
            <div className="query-header">
              <h2>SQL Console</h2>
              <div className="controls">
                <button onClick={requestHint} disabled={!sessionId || loading}>
                  Request Hint
                </button>
                <button onClick={startSession} disabled={loading}>
                  Reset Case
                </button>
              </div>
            </div>
            <textarea
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              spellCheck={false}
              className="query-input"
              rows={12}
            />
            <div className="button-row">
              <button
                className="primary"
                onClick={runQuery}
                disabled={loading || !sessionId}
              >
                {loading ? "Running..." : "Run Query"}
              </button>
              <button
                onClick={submitFinal}
                disabled={loading || !readyForFinal}
                title={
                  readyForFinal
                    ? "Submit final suspect evidence"
                    : "Unlock all clues to enable"
                }
              >
                Submit Final Report
              </button>
            </div>
          </article>

          <article className="intel-block results">
            <h2>Results</h2>
            {status && <p className="status">{status}</p>}
            {error && <p className="error">{error}</p>}
            {results && (
              <pre className="result-pre">
                {JSON.stringify(
                  {
                    rows: results.rows,
                    rowCount: results.rowCount,
                    truncated: results.truncated,
                    progress: results.progress,
                    nextObjective: results.nextObjective,
                  },
                  null,
                  2
                )}
              </pre>
            )}
            {finalMessage && (
              <div className="final-outcome">
                <p>{finalMessage}</p>
                {finalResult && (
                  <pre>{JSON.stringify(finalResult, null, 2)}</pre>
                )}
              </div>
            )}
          </article>
        </section>

        <aside className="intel-pane">
          <article className="intel-block">
            <h2>Investigation Tracks</h2>
            <ul className="objective-list">
              {levelOverview.map((level) => (
                <li
                  key={level.id}
                  className={
                    unlockedLevelIds.includes(level.id) ? "unlocked" : ""
                  }
                >
                  <span className="level-label">#{level.id}</span>
                  <div>
                    <strong>{level.title}</strong>
                    <p>{level.objective}</p>
                  </div>
                </li>
              ))}
            </ul>
          </article>

          <article className="intel-block">
            <h2>Unlocked Clues</h2>
            {clues.length === 0 && <p>No clues unlocked yet.</p>}
            <ul className="clue-log">
              {clues.map((clue) => (
                <li key={clue.id}>
                  <header>
                    <span className="level-label">#{clue.id}</span>
                    <strong>{clue.title}</strong>
                  </header>
                  <p>{clue.clue}</p>
                  <small>Hint: {clue.hint}</small>
                </li>
              ))}
            </ul>
          </article>

          <article className="intel-block">
            <h2>Latest Hint</h2>
            {hint ? (
              <div className="hint-card">
                {hint.id && <span className="level-label">#{hint.id}</span>}
                {hint.title && <strong>{hint.title}</strong>}
                {hint.objective && <p>{hint.objective}</p>}
                {hint.hint && <p className="hint-text">{hint.hint}</p>}
                {hint.message && <p>{hint.message}</p>}
              </div>
            ) : (
              <p>No hint requested yet.</p>
            )}
          </article>
        </aside>
      </main>
    </div>
  );
}

export default App;

