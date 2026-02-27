/**
 * Custom hook for managing game session state
 */

import { useState, useCallback } from "react";
import * as api from "../services/api";

const DEFAULT_QUERY = `-- Level 1: find the failed production deployment
SELECT deploy_id, commit_id, env, status, deployed_at, notes
FROM deployments
WHERE env = 'production'
ORDER BY deployed_at DESC;
`;

export function useGameSession() {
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

  /**
   * Merge incoming clues with existing ones
   */
  const mergeClues = useCallback((incoming = []) => {
    if (!incoming.length) return;
    setClues((prev) => {
      const map = new Map(prev.map((entry) => [entry.id, entry]));
      incoming.forEach((entry) => {
        map.set(entry.id, entry);
      });
      return Array.from(map.values()).sort((a, b) => a.id - b.id);
    });
  }, []);

  /**
   * Start a new game session
   */
  const startSession = useCallback(async () => {
    setLoading(true);
    setError("");
    setFinalMessage("");
    setFinalResult(null);

    try {
      const data = await api.startSession();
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
  }, []);

  /**
   * Execute a SQL query
   */
  const runQuery = useCallback(async () => {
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
      const data = await api.executeQuery(sessionId, query);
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
  }, [sessionId, query, mergeClues]);

  /**
   * Request a hint
   */
  const fetchHint = useCallback(async () => {
    if (!sessionId) return;
    setError("");

    try {
      const data = await api.requestHint(sessionId);
      setHint(data.hint);
      setStatus("Hint retrieved.");
    } catch (err) {
      console.error(err);
      setError(err.message || "Hint unavailable.");
    }
  }, [sessionId]);

  /**
   * Submit final validation
   */
  const submitFinal = useCallback(async () => {
    if (!sessionId) return;

    setLoading(true);
    setError("");
    setStatus("Validating final indictment...");

    try {
      const data = await api.validateFinal(sessionId, query);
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
  }, [sessionId, query]);

  return {
    // State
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
    // Actions
    setQuery,
    startSession,
    runQuery,
    fetchHint,
    submitFinal,
  };
}
