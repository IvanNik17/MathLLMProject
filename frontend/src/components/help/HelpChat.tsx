import { useEffect, useRef, useState } from 'react';
import { sendHelpMessage } from '../../api/api';
import './HelpChat.css';

/**
 * The hints a student can ask for, each more direct than the one before.
 * What each one says is decided by HINT_INSTRUCTIONS in llm/llm_explainer.py, which must have the same number of steps.
 */
const HINT_STEPS = [
  { name: 'Nudge', buttonLabel: 'Get a hint' },
  { name: 'Method', buttonLabel: 'Get a more direct hint' },
  { name: 'Steps', buttonLabel: 'Show me the steps' },
];

type HelpChatProps = {
  problem: string;
  studentAnswer: string;
  /** The hints the student has had so far, oldest first */
  hints: string[];
  onHintsChange: (hints: string[]) => void;
};

/** The hint section below the equation: one tab per hint, and a button that asks for the next one. */
export default function HelpChat({ problem, studentAnswer, hints, onHintsChange }: HelpChatProps) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // Which hint is showing (its position in `hints`)
  const [shownIndex, setShownIndex] = useState(hints.length - 1);

  // False once the student has left this page. A hint that arrives after that is dropped, so it can't end up on another problem.
  const isOnPage = useRef(true);
  useEffect(() => {
    isOnPage.current = true;
    return () => {
      isOnPage.current = false;
    };
  }, []);

  // undefined once every hint has been used
  const nextStep = HINT_STEPS[hints.length];

  async function handleGetHint() {
    setLoading(true);
    setError(null);

    try {
      const result = await sendHelpMessage(problem, studentAnswer, hints);
      if (!isOnPage.current) return;
      onHintsChange([...hints, result.response]);
      setShownIndex(hints.length);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not generate a hint.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="help-chat">
      <h3 className="help-chat__title">Hints</h3>

      <div className="help-chat__steps">
        {HINT_STEPS.map((step, index) => (
          <button
            key={step.name}
            type="button"
            className="help-chat__step"
            disabled={index >= hints.length}
            aria-pressed={index === shownIndex}
            onClick={() => setShownIndex(index)}
          >
            {index + 1}. {step.name}
          </button>
        ))}
      </div>

      <div aria-live="polite">
        {hints[shownIndex] && <p className="help-chat__message">{hints[shownIndex]}</p>}
      </div>

      {error && <p className="help-chat__error">{error}</p>}

      {nextStep ? (
        <button type="button" className="help-chat__next" onClick={() => void handleGetHint()} disabled={loading}>
          {loading ? 'Writing a hint...' : nextStep.buttonLabel}
        </button>
      ) : (
        <p className="help-chat__done">That was the last hint. Follow the steps, then check your answer.</p>
      )}
    </section>
  );
}
