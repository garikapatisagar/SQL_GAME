/**
 * Schema Viewer component
 */

import React from "react";

export function SchemaViewer({ schema }) {
  return (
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
  );
}
