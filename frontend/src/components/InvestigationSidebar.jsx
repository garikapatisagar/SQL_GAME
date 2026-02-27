/**
 * Investigation Sidebar component
 */

import React from "react";

export function InvestigationSidebar({ levelOverview, clues, hint, unlockedLevelIds }) {
  return (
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
  );
}
