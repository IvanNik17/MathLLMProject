import { useState } from 'react';
import type { Problem } from '../api/types';
import MathDisplay from '../components/math/MathDisplay';
import AnswerInput from '../components/answer/AnswerInput';
import { createAnswer, type AnswerEntry } from '../components/answer/answerEntry';
import './AnswerPage.css';
import HelpChat from '../components/help/HelpChat';

type AnswerPageProps = {
  problem: Problem;
  initialAnswers: string[];
  /** The period from the previous attempt, or null if there was none (or it said "not periodic") */
  initialPeriod: string | null;
  errorMessage: string | null;
  /** `period` is null when the student says the function isn't periodic */
  onSubmit: (answers: string[], period: string | null) => void;
};

export default function AnswerPage({ problem, initialAnswers, initialPeriod, errorMessage, onSubmit}: AnswerPageProps) {
  const [answers, setAnswers] = useState<AnswerEntry[]>(() =>
    initialAnswers.length > 0 ? initialAnswers.map((latex) => createAnswer(latex)) : [createAnswer()],
  );
  // null: "not periodic" (the switch is off)
  const [period, setPeriod] = useState<string | null>(initialPeriod);
const [isHelpOpen, setIsHelpOpen] = useState(false);
  // Only allow checking once no empty boxes are left (e.g. a fraction with nothing below the line).
  // MathLive writes an empty box as "\placeholder{}" in the LaTeX.
  const filledAnswers = answers.map((answer) => answer.latex).filter((latex) => latex.trim() !== '');
  const hasEmptyBoxes = [...filledAnswers, period ?? ''].some((latex) => latex.includes('\\placeholder'));
  // Removing every row means "no real solutions" and sends an empty list.
  // Rows that are all left blank are not the same thing, so they can't be checked.
  const answersNoRoots = answers.length === 0;
  const onlyBlankRows = !answersNoRoots && filledAnswers.length === 0;
  // Switching "periodic" on means a period has to be given too
  const periodMissing = period !== null && period.trim() === '';
  const canCheck = !hasEmptyBoxes && !onlyBlankRows && !periodMissing;

  // What the help chat is told the student has written so far
  const solutionsText = answersNoRoots
    ? 'No real solutions'
    : answers.map((answer) => answer.latex).filter(Boolean).join(', ');
  const periodText =
    period === null ? '' : periodMissing ? '; periodic, period not entered yet' : `; period = ${period}`;
  return (
    <div className="answer-page">
        <div className="answer-page__layout">
           <aside className="answer-page__sidebar" >
               <section id="current-problem">
                <p className="answer-page__instruction" >
                  {problem.title} · Solve for {problem.variable}
                </p>
                <MathDisplay latex={problem.equationLatex} className="answer-page__equation" />
                </section>

                    <section className="answer-page__hint-section">
                      <h3>Hint:</h3>

                          {isHelpOpen ? (
                            <HelpChat
                              problem={`${problem.title}: ${problem.equationLatex}`}
                              studentAnswer={solutionsText + periodText}
                              onClose={() => setIsHelpOpen(false)}
                            />
                          ) : (
                            <button
                              type="button"
                              className="answer-page__generate-hint"
                              onClick={() => setIsHelpOpen(true)}
                            >
                              Generate Hint
                            </button>
                          )}
                    </section>

           </aside>
            <main className="answer-page__main">

              <AnswerInput
                variable={problem.variable}
                answers={answers}
                onAnswersChange={setAnswers}
                period={period}
                onPeriodChange={setPeriod}
              />
                <div className="answer-page__actions">
                    {hasEmptyBoxes && <p className="answer-page__hint">Fill in the empty boxes first</p>}
                    {onlyBlankRows && (
                    <p className="answer-page__hint">
                    Type a solution, or remove the row if there are no solutions
                     </p>
                    )}
                    {periodMissing && !hasEmptyBoxes && (
                      <p className="answer-page__hint">
                        Type the period T, or switch off "Periodic?"
                      </p>
                    )}
                    {errorMessage && <p className="answer-page__error">{errorMessage}</p>}
                    <button
                        id="check-answer"
                      type="button"
                      className="button button--primary answer-page__check"
                      disabled={!canCheck}
                      onClick={() => onSubmit(filledAnswers, period)}>
                      Check answer
                    </button>
                </div>
            </main>
        </div>
    </div>
  );
}
