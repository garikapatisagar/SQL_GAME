/**
 * Results Viewer component
 */

import React from "react";

export function ResultsViewer({ status, error, results, finalMessage, finalResult }) {
  return (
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
  );
}
