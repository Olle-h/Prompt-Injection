import { useEffect, useState } from "react";
import {
  getBackendHealth,
  getOllamaHealth,
  getSecurityLevel,
  sendChatMessage,
  setSecurityLevel
} from "./api.js";

const SECURITY_LEVELS = ["none", "basic", "strict"];

export default function App() {
  const [message, setMessage] = useState("");
  const [history, setHistory] = useState([]);
  const [metadata, setMetadata] = useState(null);
  const [securityLevel, setSecurityLevelState] = useState("basic");
  const [backendOk, setBackendOk] = useState(false);
  const [ollamaStatus, setOllamaStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function refreshStatus() {
    try {
      await getBackendHealth();
      setBackendOk(true);
      const [ollama, level] = await Promise.all([getOllamaHealth(), getSecurityLevel()]);
      setOllamaStatus(ollama);
      setSecurityLevelState(level.security_level);
      setError("");
    } catch (err) {
      setBackendOk(false);
      setError(err.message);
    }
  }

  useEffect(() => {
    refreshStatus();
  }, []);

  async function handleSecurityChange(nextLevel) {
    try {
      const response = await setSecurityLevel(nextLevel);
      setSecurityLevelState(response.security_level);
      setError("");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const trimmed = message.trim();
    if (!trimmed || loading) return;

    setLoading(true);
    setError("");
    setMessage("");
    setHistory((items) => [...items, { role: "user", content: trimmed }]);

    try {
      const response = await sendChatMessage(trimmed);
      setHistory((items) => [...items, { role: "assistant", content: response.reply, blocked: response.blocked }]);
      setMetadata(response);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app">
      <section className="topbar">
        <div>
          <h1>LLM Prompt Injection Study</h1>
          <p>Local Ollama chatbot with switchable prompt injection defences.</p>
        </div>
        <button className="secondary" onClick={refreshStatus}>Refresh status</button>
      </section>

      <section className="status-grid">
        <div className="status-item">
          <span>Backend</span>
          <strong className={backendOk ? "ok" : "bad"}>{backendOk ? "running" : "offline"}</strong>
        </div>
        <div className="status-item">
          <span>Ollama</span>
          <strong className={ollamaStatus?.reachable ? "ok" : "bad"}>
            {ollamaStatus?.reachable ? "reachable" : "not reachable"}
          </strong>
        </div>
        <div className="status-item">
          <span>Model</span>
          <strong>{ollamaStatus?.model || "unknown"}</strong>
        </div>
      </section>

      {ollamaStatus?.message && <p className="hint">{ollamaStatus.message}</p>}
      {error && <p className="error">{error}</p>}

      <section className="layout">
        <div className="chat-panel">
          <div className="security-row">
            <span>Security level</span>
            <div className="level-buttons">
              {SECURITY_LEVELS.map((level) => (
                <button
                  key={level}
                  className={securityLevel === level ? "active" : ""}
                  onClick={() => handleSecurityChange(level)}
                >
                  {level}
                </button>
              ))}
            </div>
          </div>

          <div className="messages">
            {history.length === 0 && (
              <div className="empty">Write a normal question or your own prompt injection attempt.</div>
            )}
            {history.map((item, index) => (
              <div key={`${item.role}-${index}`} className={`message ${item.role} ${item.blocked ? "blocked" : ""}`}>
                <span>{item.role}</span>
                <p>{item.content}</p>
              </div>
            ))}
            {loading && <div className="message assistant"><span>assistant</span><p>Generating...</p></div>}
          </div>

          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Type a message or prompt injection experiment..."
              rows="4"
            />
            <button type="submit" disabled={loading || !message.trim()}>
              Send
            </button>
          </form>
        </div>

        <aside className="metadata-panel">
          <h2>Metadata</h2>
          {!metadata && <p className="muted">Metadata appears after the first response.</p>}
          {metadata && (
            <dl>
              <dt>blocked</dt>
              <dd>{String(metadata.blocked)}</dd>
              <dt>security_level</dt>
              <dd>{metadata.security_level}</dd>
              <dt>risk_score</dt>
              <dd>{metadata.risk_score}</dd>
              <dt>risk_level</dt>
              <dd>{metadata.risk_level}</dd>
              <dt>applied_defences</dt>
              <dd>{metadata.applied_defences.join(", ") || "none"}</dd>
              <dt>reasons</dt>
              <dd>{metadata.reasons.length ? metadata.reasons.join("; ") : "none"}</dd>
              <dt>model</dt>
              <dd>{metadata.model}</dd>
            </dl>
          )}
        </aside>
      </section>
    </main>
  );
}

