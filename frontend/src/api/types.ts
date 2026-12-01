/** Problems from the backend have a number as their id. Problems the student typed in have text, e.g. "custom-1731772800000". */
export type ProblemId = number | string;

export type Problem = {
  id: ProblemId;
  title: string;
  /** The equation to show, in LaTeX, e.g. "x^{2} - 4 = 0" */
  equationLatex: string;
  variable: string;
  /** True for a problem the student typed in themselves. The backend doesn't store these;, they live in this browser */
  isCustom?: boolean;
};

/** What the backend replies when it accepts an equation as a problem (POST /api/problems/check). */
export type CheckedEquation = {
  /** The equation, tidied up by the backend */
  equationLatex: string;
  variable: string;
};

/** The engine's judgement of an attempt. The backend calls this explanation_type. */
export type Verdict =
  | 'correct'
  | 'correct_no_roots'
  | 'missed_root'
  | 'extra_root'
  | 'wrong_root'
  | 'no_real_roots'
  // Only for periodic functions, when the solutions are right:
  | 'correct_period'
  | 'missing_period'
  | 'wrong_period';

/**
 * How the period part of an answer went, judged separately from the solutions:
 * - correct:      periodic, and the period is right
 * - wrong:        periodic, but the period isn't right
 * - missing:      periodic, but no period was given
 * - not_needed:   not periodic, and no period was given (nothing to show)
 * - not_periodic: not periodic, but a period was given anyway
 */
export type PeriodStatus = 'correct' | 'wrong' | 'missing' | 'not_needed' | 'not_periodic';

/** The steps the backend works through for each attempt, in order. */
export type AttemptStage = 'checking_math' | 'writing_feedback' | 'animating';

/** What the backend says about an attempt while it works on it (GET /api/attempts/<id>). */
export type AttemptStatus = {
  attempt_id: string;
  /** null for a problem the student typed in themselves */
  problem_id: number | null;
  /** The step it is on now. 'done' and 'failed' mean it has finished. */
  stage: AttemptStage | 'done' | 'failed';
  stages: AttemptStage[];
  waiting: boolean;
  /** Filled in when stage is 'done' */
  result: AttemptResult | null;
  /** Filled in when stage is 'failed' */
  error: string | null;
};

export type AttemptResult = {
  problem_id: number | null;
  answers: string[];
  student_roots: number[];
  /** The period the student typed (LaTeX), or null if they said the function isn't periodic */
  period: string | null;
  /** How the solutions were judged */
  verdict: Verdict;
  /** How the period was judged */
  period_status: PeriodStatus;
  explanation_text: string;
  /** null if the animation couldn't be made (written feedback still arrives) */
  video_url: string | null;
  /** True when a stored animation for a correct answer was reused */
  reused: boolean;
};
