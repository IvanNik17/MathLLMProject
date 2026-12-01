import { useState } from 'react';
import type { AttemptResult, Problem } from '../api/types';
import AttemptSummary from '../components/attempt/AttemptSummary';
import VerdictCard from '../components/feedback/VerdictCard';
import './FeedbackPage.css';

type FeedbackPageProps = {
  problem: Problem;
  answers: string[];
  /** The period the student gave, or null if they said the function isn't periodic */
  period: string | null;
  result: AttemptResult;
  onTryAgain: () => void;
  onNextProblem: () => void;
};

/** The backend's verdict, written feedback and explanation video. */
export default function FeedbackPage({ problem, answers, period, result, onTryAgain, onNextProblem }: FeedbackPageProps) {
  const [videoFailed, setVideoFailed] = useState(false);

  return (
    <div className="feedback-page">
      <AttemptSummary problem={problem} answers={answers} period={period} layout="row" />

      <div className="feedback-page__body">
        <div className="feedback-page__video-frame">
          {/* video_url is null when the backend couldn't make the animation */}
          {videoFailed || !result.video_url ? (
            <p className="feedback-page__video-error">The explanation video couldn't be loaded.</p>
          ) : (
            // muted is required for autoPlay in most browsers (the videos have no sound anyway)
            <video
              className="feedback-page__video"
              src={result.video_url}
              controls
              autoPlay
              muted
              playsInline
              onError={() => setVideoFailed(true)}
            />
          )}
        </div>

        <VerdictCard
          verdict={result.verdict}
          answeredNoRoots={result.student_roots.length === 0}
          periodStatus={result.period_status}
          explanation={result.explanation_text}
          onTryAgain={onTryAgain}
          onNextProblem={onNextProblem}
        />
      </div>
    </div>
  );
}