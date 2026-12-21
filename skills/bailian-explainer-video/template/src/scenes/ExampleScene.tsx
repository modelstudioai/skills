import React from "react";
import { Sequence } from "remotion";
import { Card, SceneFrame, SceneShell, Terminal, useSlideUp } from "../components";
import dialogue from "../dialogue.json";
import { colors, FPS } from "../theme";
import { answerStartOf, DialogueEntry } from "../timeline";

// 示例幕：节拍 = start + 比例 × 实测答秒，比例按旁白顺序设计，保证元素都落在答窗口内。
export const ExampleScene: React.FC = () => {
  const entry = (dialogue as Record<string, DialogueEntry>).s1;
  const start = answerStartOf(entry.questionSeconds);
  const cardDelay = start + 0.05 * entry.answerSeconds;
  const terminalDelay = start + 0.45 * entry.answerSeconds;
  const cardStyle = useSlideUp(cardDelay, 30);
  const terminalStyle = useSlideUp(terminalDelay, 30);
  return (
    <SceneFrame sceneId="s1">
      <SceneShell kicker="EXAMPLE" title="幕标题占位">
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <div style={cardStyle}>
            <Card num="01">
              <div style={{ fontSize: 28, fontWeight: 800, color: colors.text }}>
                要点标题占位
              </div>
              <div style={{ fontSize: 22, color: colors.muted, lineHeight: 1.5 }}>
                要点说明占位，替换为剧本里的事实。
              </div>
            </Card>
          </div>
          <div style={terminalStyle}>
            <Sequence from={Math.round(terminalDelay * FPS)} layout="none">
              <Terminal lines={["$ bl example command"]} typedChars={12} />
            </Sequence>
          </div>
        </div>
      </SceneShell>
    </SceneFrame>
  );
};