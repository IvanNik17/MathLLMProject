import type { AttemptResult, AttemptStatus, CheckedEquation, Problem } from './types';

const API_BASE = '/api';

/** How often to ask the backend how an attempt is going, in milliseconds */
const POLL_INTERVAL = 1000;


async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(API_BASE + path, options);

  if (!response.ok) {
    let message = `The server answered ${response.status} ${response.statusText} for ${path}`;

    try {
      const errorData = await response.json();

      if (typeof errorData.detail === 'object' && errorData.detail !== null) {
        message = errorData.detail.message ?? message;
      } else if (typeof errorData.detail === 'string') {
        message = errorData.detail;
      }
    } catch {
      // Keep the fallback message if the response isn't valid JSON.
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

/** Waits the given number of milliseconds */
function wait(milliseconds: number) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}


/** Gets the list of all problems */
export async function fetchProblems(): Promise<Problem[]> {
  return request<Problem[]>('/problems');
}

/**
 * Asks the backend whether an equation the student typed can be used as a problem.
 * If it can't, this throws an Error whose message says why (e.g. "Use x as the only letter").
 */
export async function checkCustomProblem(equationLatex: string): Promise<CheckedEquation> {
  return request<CheckedEquation>('/problems/check', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ equation_latex: equationLatex }),
  });
}

/**
 * Sends the student's answers for a problem and waits for the backend's verdict.
 * `period` is the period the student typed (LaTeX), or null if they said the function isn't periodic.
 */
export async function submitAttempt(
  problem: Problem,
  answers: string[],
  period: string | null,
  onProgress?: (status: AttemptStatus) => void,
): Promise<AttemptResult> {
  // The backend knows its own problems by id. It doesn't store the student's own problems, so for those we send the equation itself.
  const whichProblem = problem.isCustom
    ? { equation_latex: problem.equationLatex }
    : { problem_id: problem.id };

  let status = await request<AttemptStatus>('/attempts', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      ...whichProblem,
      answers: answers,
      period: period,
    }),
  });

  while (status.stage !== 'done' && status.stage !== 'failed') {
    onProgress?.(status);
    await wait(POLL_INTERVAL);
    status = await request<AttemptStatus>(`/attempts/${status.attempt_id}`);
  }

  if (status.stage === 'failed' || !status.result) {
    throw new Error(status.error ?? 'Something went wrong when checking your answer.');
  }
  return status.result;
}

/** Response from the AI tutor */
export type HelpResponse = {
  response: string;
};

/**
 * Asks the AI tutor for the next hint.
 * `previousHints` are the hints the student already has for this problem: the more there are, the more direct the next one is.
 */
export async function sendHelpMessage(
  problem: string,
  studentAnswer: string,
  previousHints: string[],
): Promise<HelpResponse> {
  return request<HelpResponse>('/help', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      problem,
      student_answer: studentAnswer,
      previous_hints: previousHints,
    }),
  });
}