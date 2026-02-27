/**
 * Case Brief component
 */

import React from "react";

export function CaseBrief({ caseBrief }) {
  return (
    <article className="intel-block case-brief">
      <h2>Case Brief</h2>
      <p>{caseBrief}</p>
    </article>
  );
}
