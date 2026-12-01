import type { PeriodStatus, Verdict } from '../../api/types';

export type VerdictTone = 'correct' | 'partial' | 'incorrect';

export type VerdictDisplay = {
  title: string;
  /** How the solutions went */
  subtitle: string;
  /** How the period went, or null when there is nothing to say about it (not periodic, and no period given) */
  periodNote: PeriodNote | null;
  tone: VerdictTone;
};

type PeriodNote = {
  text: string;
  /** False when the period part of the answer was wrong or missing */
  isRight: boolean;
};

type RootDisplay = { subtitle: string; tone: VerdictTone };

const ALL_SOLUTIONS_FOUND: RootDisplay = { subtitle: 'You found every solution', tone: 'correct' };

/**
 * How the solutions went, for each verdict the backend can send.
 * The three *_period verdicts all mean the solutions were right; what happened with the period comes from period_status instead.
 */
const ROOT_DISPLAYS: Record<Verdict, RootDisplay> = {
  correct: ALL_SOLUTIONS_FOUND,
  correct_period: ALL_SOLUTIONS_FOUND,
  missing_period: ALL_SOLUTIONS_FOUND,
  wrong_period: ALL_SOLUTIONS_FOUND,
  missed_root: { subtitle: "You're missing a solution", tone: 'partial' },
  extra_root: { subtitle: "One of your answers isn't a solution", tone: 'partial' },
  wrong_root: { subtitle: "Your answer isn't a solution", tone: 'incorrect' },
  no_real_roots: { subtitle: 'This equation has no real solutions', tone: 'incorrect' },
  correct_no_roots: { subtitle: 'This equation has no real solutions', tone: 'correct' },
};

/** Shown instead of missed_root when the student answered "no real solutions" but there are some */
const NO_ANSWER_MISSED: RootDisplay = {
  subtitle: 'This equation does have real solutions',
  tone: 'incorrect',
};

/** How the period went, for each period_status the backend can send */
const PERIOD_NOTES: Record<PeriodStatus, PeriodNote | null> = {
  correct: { text: 'Your period is right', isRight: true },
  wrong: { text: "Your period isn't right", isRight: false },
  missing: { text: 'The function is periodic, so a period is needed too', isRight: false },
  not_periodic: { text: "The function isn't periodic, so it has no period", isRight: false },
  // Not periodic, and no period given: nothing to say
  not_needed: null,
};

const TITLES: Record<VerdictTone, string> = {
  correct: 'Correct',
  partial: 'Partly correct',
  incorrect: 'Not quite',
};

/**
 * Puts together the verdict shown to the student from the two separate results: the solutions (`verdict`) and the period (`periodStatus`).
 * `answeredNoRoots` is true when the student submitted no solutions, i.e. said there are none.
 */
export function getVerdictDisplay(
  verdict: string,
  answeredNoRoots = false,
  periodStatus: string = 'not_needed',
): VerdictDisplay {
  // The backend calls this missed_root, but "partly correct" would be wrong when nothing was found
  const root =
    verdict === 'missed_root' && answeredNoRoots
      ? NO_ANSWER_MISSED
      : (ROOT_DISPLAYS[verdict as Verdict] ?? { subtitle: verdict, tone: 'partial' });

  const periodNote = PERIOD_NOTES[periodStatus as PeriodStatus] ?? null;

  // Right solutions with a wrong or missing period is only partly correct. Otherwise the solutions decide.
  const tone: VerdictTone = root.tone === 'correct' && periodNote && !periodNote.isRight ? 'partial' : root.tone;

  return { title: TITLES[tone], subtitle: root.subtitle, periodNote, tone };
}

/** True when the whole answer was right, solutions and period (used for the ticks in the problem list) */
export function isCorrectAnswer(verdict: string, answeredNoRoots: boolean, periodStatus: string) {
  return getVerdictDisplay(verdict, answeredNoRoots, periodStatus).tone === 'correct';
}
