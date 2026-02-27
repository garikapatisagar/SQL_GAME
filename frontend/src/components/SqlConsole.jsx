/**
 * SQL Console component
 */

import React from "react";

export function SqlConsole({
  query,
  onQueryChange,
  onRunQuery,
  onRequestHint,
  onResetCase,
  onSubmitFinal,
  loading,
  sessionId,
  readyForFinal,
}) {
  return (
    <article className="intel-block query-runner">
      <div className="query-header">
        <h2>SQL Console</h2>
        <div className="controls">
          <button onClick={onRequestHint} disabled={!sessionId || loading}>
            Request Hint
          </button>
          <button onClick={onResetCase} disabled={loading}>
            Reset Case
          </button>
        </div>
      </div>
      <textarea
        value={query}
        onChange={(e) => onQueryChange(e.target.value)}
        spellCheck={false}
        className="query-input"
        rows={12}
      />
      <div className="button-row">
        <button
          className="primary"
          onClick={onRunQuery}
          disabled={loading || !sessionId}
        >
          {loading ? "Running..." : "Run Query"}
        </button>
        <button
          onClick={onSubmitFinal}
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
  );
}
