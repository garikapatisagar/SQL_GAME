/**
 * Header component for Shadow Query application
 */

import React from "react";

export function Header({ sessionId }) {
  return (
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
  );
}
