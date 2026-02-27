/**
 * Main App Component for Shadow Query
 * Refactored with proper component architecture
 */

import React, { useEffect, useMemo } from "react";
import { useGameSession } from "./hooks/useGameSession";
import { Header } from "./components/Header";
import { CaseBrief } from "./components/CaseBrief";
import { SchemaViewer } from "./components/SchemaViewer";
import { SqlConsole } from "./components/SqlConsole";
import { ResultsViewer } from "./components/ResultsViewer";
import { InvestigationSidebar } from "./components/InvestigationSidebar";

function App() {
  const {
    sessionId,
    caseBrief,
    schema,
    levelOverview,
    query,
    results,
    clues,
    hint,
    status,
    loading,
    error,
    finalMessage,
    finalResult,
    setQuery,
    startSession,
    runQuery,
    fetchHint,
    submitFinal,
  } = useGameSession();

  // Initialize session on mount
  useEffect(() => {
    startSession();
  }, []);

  // Computed values
  const progress = useMemo(() => results?.progress ?? [], [results]);
  const unlockedLevelIds = useMemo(() => clues.map((c) => c.id), [clues]);
  const readyForFinal = progress.includes(5) || unlockedLevelIds.includes(5);

  return (
    <div className="app-shell">
      <Header sessionId={sessionId} />

      <main className="app-main">
        <section className="console-pane">
          <CaseBrief caseBrief={caseBrief} />
          <SchemaViewer schema={schema} />
          <SqlConsole
            query={query}
            onQueryChange={setQuery}
            onRunQuery={runQuery}
            onRequestHint={fetchHint}
            onResetCase={startSession}
            onSubmitFinal={submitFinal}
            loading={loading}
            sessionId={sessionId}
            readyForFinal={readyForFinal}
          />
          <ResultsViewer
            status={status}
            error={error}
            results={results}
            finalMessage={finalMessage}
            finalResult={finalResult}
          />
        </section>

        <InvestigationSidebar
          levelOverview={levelOverview}
          clues={clues}
          hint={hint}
          unlockedLevelIds={unlockedLevelIds}
        />
      </main>
    </div>
  );
}

export default App;
