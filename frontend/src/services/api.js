/**
 * API Service for Shadow Query application.
 * Handles all communication with the backend API.
 */

const API_BASE =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8000";

/**
 * API error class for structured error handling
 */
export class ApiError extends Error {
  constructor(message, statusCode, details = null) {
    super(message);
    this.name = "ApiError";
    this.statusCode = statusCode;
    this.details = details;
  }
}

/**
 * Make a fetch request with error handling
 * @param {string} url - The URL to fetch
 * @param {object} options - Fetch options
 * @returns {Promise<any>} The response data
 */
async function fetchWithErrorHandling(url, options = {}) {
  try {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
      throw new ApiError(
        data.detail || "Request failed",
        response.status,
        data.extra
      );
    }

    return data;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError(
      error.message || "Network error occurred",
      500
    );
  }
}

/**
 * Start a new game session
 * @returns {Promise<object>} Session data
 */
export async function startSession() {
  return fetchWithErrorHandling(`${API_BASE}/api/start`);
}

/**
 * Execute a SQL query
 * @param {string} sessionId - Session identifier
 * @param {string} query - SQL query to execute
 * @returns {Promise<object>} Query results
 */
export async function executeQuery(sessionId, query) {
  return fetchWithErrorHandling(`${API_BASE}/api/query`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      sessionId,
      query,
    }),
  });
}

/**
 * Request a hint for a level
 * @param {string} sessionId - Session identifier
 * @param {number|null} level - Optional level ID
 * @returns {Promise<object>} Hint data
 */
export async function requestHint(sessionId, level = null) {
  const payload = { sessionId };
  if (level !== null) {
    payload.level = level;
  }

  return fetchWithErrorHandling(`${API_BASE}/api/hints`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
}

/**
 * Submit final validation query
 * @param {string} sessionId - Session identifier
 * @param {string} query - Final query to validate
 * @returns {Promise<object>} Validation result
 */
export async function validateFinal(sessionId, query) {
  return fetchWithErrorHandling(`${API_BASE}/api/validate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      sessionId,
      query,
    }),
  });
}
