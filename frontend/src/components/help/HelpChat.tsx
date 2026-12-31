
import { sendHelpMessage } from '../../api/api';
import './HelpChat.css';
import { useEffect, useRef, useState } from 'react';

type HelpChatProps = {
  problem: string;
  studentAnswer: string;
  onClose: () => void;
};

export default function HelpChat({
  problem,
  studentAnswer,
  onClose,
}: HelpChatProps) {
  const [hint, setHint] = useState<string | null>(null);
  const [detailedHint, setDetailedHint] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const initialHintRequested = useRef(false);

  // Generate the initial hint
  async function handleGetHint() {
    if (loading) return;

    setLoading(true);
    setError(null);

    try {
      const result = await sendHelpMessage(problem, studentAnswer);
      setHint(result.response);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Could not generate a hint.',
      );
    } finally {
      setLoading(false);
    }
  }

  // Ask the AI to elaborate on the original hint
  async function handleElaborate() {
    if (loading || !hint) return;

    setLoading(true);
    setError(null);

    try {
      const result = await sendHelpMessage(
        problem,
        studentAnswer,
        hint,
      );

      setDetailedHint(result.response);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Could not generate a more detailed explanation.',
      );
    } finally {
      setLoading(false);
    }
  }

  // Automatically generate the initial hint
  useEffect(() => {
    if (initialHintRequested.current) return;

    initialHintRequested.current = true;
    void handleGetHint();
  }, []);

  return (
    <section className="help-chat">
      <button
        type="button"
        onClick={onClose}
        className="help-chat__close"
        aria-label="Close help"
      >
        ×
      </button>

      {loading && !hint && (
        <p>Generating hint...</p>
      )}

      {hint && (
        <>
          {/* Original hint */}
          <div className="help-chat__message" aria-live="polite">
            {hint}
          </div>

          {/* Detailed explanation */}
          {detailedHint && (
            <div
              className="help-chat__message help-chat__message--detailed"
              aria-live="polite"
            >
              <strong>More detailed explanation:</strong>
              <p>{detailedHint}</p>
            </div>
          )}

          {/* Explain in more detail button */}
          {!detailedHint && (
            <button
              type="button"
              className="help-chat__send"
              onClick={() => void handleElaborate()}
              disabled={loading}
            >
              {loading
                ? 'Generating explanation...'
                : 'Explain in more detail'}
            </button>
          )}
        </>
      )}

      {error && (
        <p className="help-chat__error">{error}</p>
      )}
    </section>
  );
}
