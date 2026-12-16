import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import dialogue from "./dialogue.json";
import { colors, fonts, LEAD_SECONDS } from "./theme";
import { answerStartOf, DialogueEntry } from "./timeline";

const book = dialogue as Record<string, DialogueEntry>;

export const useFade = (delaySeconds = 0, durationSeconds = 0.5) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return interpolate(
    frame,
    [delaySeconds * fps, (delaySeconds + durationSeconds) * fps],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
};

export const useSlideUp = (delaySeconds = 0, distance = 40) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = spring({
    frame: frame - delaySeconds * fps,
    fps,
    config: { damping: 200 },
    durationInFrames: 20,
  });
  return {
    opacity: progress,
    transform: "translateY(" + (1 - progress) * distance + "px)",
  };
};

export const usePop = (delaySeconds = 0) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({
    frame: frame - delaySeconds * fps,
    fps,
    config: { damping: 14, stiffness: 120, mass: 0.8 },
  });
};

const Background: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        "radial-gradient(1600px 900px at 50% -20%, " + colors.bgLight + " 0%, " + colors.bg + " 70%)",
    }}
  />
);

export const SpeechBubble: React.FC<{
  name: string;
  nameColor?: string;
  text: string;
  delay: number;
  fontSize?: number;
  style?: React.CSSProperties;
}> = ({ name, nameColor = colors.accent, text, delay, fontSize = 24, style }) => {
  const bubbleStyle = useSlideUp(delay, 24);
  return (
    <div style={{ ...bubbleStyle, ...style }}>
      <div style={{ fontSize: 22, fontWeight: 800, color: nameColor, marginBottom: 8 }}>
        {name}
      </div>
      <div
        style={{
          background: colors.panel,
          border: "1px solid " + colors.panelBorder,
          borderRadius: 16,
          padding: "16px 22px",
          fontSize,
          lineHeight: 1.5,
          color: colors.text,
        }}
      >
        {text}
      </div>
    </div>
  );
};

const DialogueBand: React.FC<{ sceneId: string }> = ({ sceneId }) => {
  const entry = book[sceneId];
  const answerStart = answerStartOf(entry.questionSeconds);
  return (
    <div
      style={{
        position: "absolute",
        left: 100,
        right: 100,
        bottom: 24,
        display: "flex",
        gap: 36,
        alignItems: "flex-end",
      }}
    >
      {entry.question ? (
        <SpeechBubble
          name={entry.questionRole}
          text={entry.question}
          delay={LEAD_SECONDS}
          fontSize={26}
          style={{ width: 700, flexShrink: 0 }}
        />
      ) : null}
      <SpeechBubble
        name={entry.answerRole}
        text={entry.answer}
        delay={answerStart}
        fontSize={24}
        style={{ flex: 1 }}
      />
    </div>
  );
};

export const SceneFrame: React.FC<{
  sceneId: string;
  children: React.ReactNode;
  band?: boolean;
}> = ({ sceneId, children, band = true }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const entry = book[sceneId];
  const answerStart = answerStartOf(entry.questionSeconds);
  const fadeIn = interpolate(frame, [0, 0.4 * fps], [0, 1], {
    extrapolateRight: "clamp",
  });
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 0.35 * fps, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp" },
  );
  const answerFile = entry.questionSeconds > 0 ? sceneId + "-1.wav" : sceneId + "-0.wav";
  return (
    <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut), fontFamily: fonts.sans }}>
      <Background />
      {entry.questionSeconds > 0 ? (
        <Sequence from={Math.round(LEAD_SECONDS * fps)} layout="none">
          <Audio src={staticFile("audio/" + sceneId + "-0.wav")} />
        </Sequence>
      ) : null}
      <Sequence from={Math.round(answerStart * fps)} layout="none">
        <Audio src={staticFile("audio/" + answerFile)} />
      </Sequence>
      {children}
      {band ? <DialogueBand sceneId={sceneId} /> : null}
    </AbsoluteFill>
  );
};

export const SceneShell: React.FC<{
  kicker: string;
  title: string;
  children: React.ReactNode;
  titleDelay?: number;
}> = ({ kicker, title, children, titleDelay = 0.15 }) => {
  const kickerStyle = useSlideUp(titleDelay, 24);
  const titleStyle = useSlideUp(titleDelay + 0.15, 32);
  return (
    <AbsoluteFill style={{ padding: "56px 100px 300px", color: colors.text }}>
      <div style={{ ...kickerStyle, display: "flex", alignItems: "center", gap: 16 }}>
        <div style={{ width: 46, height: 8, borderRadius: 4, background: colors.accent }} />
        <span style={{ fontSize: 26, letterSpacing: 6, color: colors.muted, fontWeight: 700 }}>
          {kicker}
        </span>
      </div>
      <h1
        style={{
          ...titleStyle,
          fontSize: 62,
          fontWeight: 900,
          margin: "14px 0 0",
          lineHeight: 1.2,
          color: colors.text,
        }}
      >
        {title}
      </h1>
      <div style={{ flex: 1, marginTop: 28, position: "relative" }}>{children}</div>
    </AbsoluteFill>
  );
};

const NumberBadge: React.FC<{ num: string }> = ({ num }) => (
  <div
    style={{
      width: 68,
      height: 68,
      borderRadius: 16,
      background: colors.track,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      flexShrink: 0,
    }}
  >
    <span style={{ fontSize: 36, fontWeight: 900, color: colors.accent }}>{num}</span>
  </div>
);

export const Card: React.FC<{
  style?: React.CSSProperties;
  bodyStyle?: React.CSSProperties;
  children: React.ReactNode;
  num?: string;
  leader?: boolean;
}> = ({ style, bodyStyle, children, num, leader }) => {
  const cardBody = (extra?: React.CSSProperties) => (
    <div
      style={{
        background: colors.panel,
        border: "1px solid " + colors.panelBorder,
        borderRadius: 16,
        padding: "20px 26px",
        ...bodyStyle,
        ...extra,
      }}
    >
      {num ? (
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <NumberBadge num={num} />
          <div style={{ flex: 1 }}>{children}</div>
        </div>
      ) : (
        children
      )}
    </div>
  );
  if (!leader) return cardBody(style);
  return (
    <div style={{ display: "flex", alignItems: "center", ...style }}>
      <div style={{ width: 64, borderTop: "3px dashed " + colors.leader, flexShrink: 0 }} />
      <div
        style={{
          width: 10,
          height: 10,
          borderRadius: 5,
          background: colors.leader,
          margin: "0 16px 0 10px",
          flexShrink: 0,
        }}
      />
      <div style={{ flex: 1 }}>{cardBody()}</div>
    </div>
  );
};

export const Chip: React.FC<{
  children: React.ReactNode;
  color?: string;
  style?: React.CSSProperties;
}> = ({ children, color = colors.accent, style }) => (
  <span
    style={{
      display: "inline-flex",
      alignItems: "center",
      padding: "7px 20px",
      borderRadius: 999,
      border: "1.5px solid " + color,
      color,
      fontSize: 26,
      fontFamily: fonts.mono,
      fontWeight: 600,
      ...style,
    }}
  >
    {children}
  </span>
);

export const Terminal: React.FC<{
  lines: string[];
  style?: React.CSSProperties;
  typedChars?: number;
}> = ({ lines, style, typedChars }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fullText = lines.join("\n");
  const visible =
    typedChars === undefined
      ? fullText
      : fullText.slice(0, Math.floor((frame / fps) * typedChars));
  const cursorOn = Math.floor(frame / (fps / 2)) % 2 === 0;
  return (
    <div
      style={{
        background: colors.terminal,
        borderRadius: 16,
        padding: "20px 28px",
        fontFamily: fonts.mono,
        fontSize: 28,
        lineHeight: 1.7,
        color: colors.terminalText,
        whiteSpace: "pre-wrap",
        ...style,
      }}
    >
      <div style={{ display: "flex", gap: 10, marginBottom: 14 }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((dotColor) => (
          <div
            key={dotColor}
            style={{ width: 14, height: 14, borderRadius: 7, background: dotColor }}
          />
        ))}
      </div>
      {visible}
      {typedChars !== undefined && visible.length < fullText.length ? (
        <span style={{ opacity: cursorOn ? 1 : 0, color: colors.accent }}>▍</span>
      ) : null}
    </div>
  );
};
