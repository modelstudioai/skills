import { FPS, GAP_SECONDS, LEAD_SECONDS, TAIL_SECONDS } from "./theme";

export type DialogueEntry = {
  question: string;
  answer: string;
  questionRole: string;
  answerRole: string;
  questionSeconds: number;
  answerSeconds: number;
  answerScale: number;
};

// 旁白幕 questionSeconds=0，问/答之间的 GAP 折叠为 0。
export const gapOf = (questionSeconds: number) =>
  questionSeconds > 0 ? GAP_SECONDS : 0;

export const answerStartOf = (questionSeconds: number) =>
  LEAD_SECONDS + questionSeconds + gapOf(questionSeconds);

export const sceneFrames = (questionSeconds: number, answerSeconds: number) =>
  Math.ceil(
    (LEAD_SECONDS + questionSeconds + gapOf(questionSeconds) + answerSeconds + TAIL_SECONDS) * FPS,
  );