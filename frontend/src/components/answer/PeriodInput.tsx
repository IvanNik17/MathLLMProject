import type { MathfieldElement } from 'mathlive';
import MathDisplay from '../math/MathDisplay';
import MathField from '../math/MathField';

type PeriodInputProps = {
  /**
   * The period the student typed, in LaTeX.
   * null means the box is unticked: the student is answering that the function isn't periodic.
   * '' means the box is ticked but nothing has been typed yet.
   */
  period: string | null;
  onPeriodChange: (period: string | null) => void;
  /** Called when the period field gains focus, so the shortcut buttons can type into it */
  onFocus: (field: MathfieldElement) => void;
};

/** The "Is the function periodic?" tick box, and the period field it opens. */
export default function PeriodInput({ period, onPeriodChange, onFocus }: PeriodInputProps) {
  const isPeriodic = period !== null;

  return (
    <div className="period-input" id="periodic">
      {/* A button acting as a checkbox, so it can show ✓ / ✕ instead of the browser's own box */}
      <button
        type="button"
        role="checkbox"
        aria-checked={isPeriodic}
        className={`period-input__toggle${isPeriodic ? ' is-checked' : ''}`}
        // Unticking throws away the typed period: an unticked box always means "not periodic"
        onClick={() => onPeriodChange(isPeriodic ? null : '')}
      >
        <span className="period-input__box" aria-hidden="true">
          {isPeriodic ? '✓' : '✕'}
        </span>
        Is the function periodic?
      </button>

      {isPeriodic && (
        <>
          <p className="period-input__hint">
            List the solutions from 0 up to (but not including) one period, then give the length of
            the period.
          </p>

          <div className="answer-row">
            <MathDisplay latex="\text{Period} =" className="answer-row__label" />
            <MathField
              value={period}
              onChange={(latex) => onPeriodChange(latex)}
              onFocus={onFocus}
              autoFocus
              ariaLabel="Length of the period"
            />
          </div>
        </>
      )}
    </div>
  );
}
