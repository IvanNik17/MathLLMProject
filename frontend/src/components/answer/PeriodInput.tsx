import type { MathfieldElement } from 'mathlive';
import MathDisplay from '../math/MathDisplay';
import MathField from '../math/MathField';

type PeriodInputProps = {
  /**
   * The period the student typed, in LaTeX.
   * null means the switch is off: the student is answering that the function isn't periodic.
   * '' means the switch is on but nothing has been typed yet.
   */
  period: string | null;
  onPeriodChange: (period: string | null) => void;
  /** Called when the period field gains focus, so the shortcut buttons can type into it */
  onFocus: (field: MathfieldElement) => void;
};

const PERIOD_HINT =
  'List the solutions from 0 up to one period, then give the length of the period.';

/** The "Periodic?" switch, with the small "T = [ ]" period field on the same line. */
export default function PeriodInput({ period, onPeriodChange, onFocus }: PeriodInputProps) {
  const isPeriodic = period !== null;

  return (
    <div className="period-input" id="periodic">
      <div className="period-input__line">
        {/* A button acting as an on/off switch (role="switch" tells screen readers that) */}
        <button
          type="button"
          role="switch"
          aria-checked={isPeriodic}
          className={`period-input__switch${isPeriodic ? ' is-on' : ''}`}
          title={PERIOD_HINT}
          // Switching off throws away the typed period: off always means "not periodic"
          onClick={() => onPeriodChange(isPeriodic ? null : '')}
        >
          <span className="period-input__label">Periodic?</span>
          <span className="period-input__track" aria-hidden="true">
            <span className="period-input__thumb" />
          </span>
        </button>

        <div className={`period-input__field${isPeriodic ? '' : ' is-disabled'}`}>
          <MathDisplay latex="T =" className="period-input__symbol" />
          {isPeriodic ? (
            <MathField
              value={period}
              onChange={(latex) => onPeriodChange(latex)}
              onFocus={onFocus}
              autoFocus
              ariaLabel="Length of the period"
            />
          ) : (
            // Shown while the switch is off, so the field doesn't jump in when it is switched on
            <span className="period-input__empty" aria-hidden="true">
              –
            </span>
          )}
        </div>
      </div>

      {isPeriodic && <p className="period-input__hint">{PERIOD_HINT}</p>}
    </div>
  );
}
