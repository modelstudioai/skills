import React from "react";
import { Composition, Sequence } from "remotion";
import dialogue from "./dialogue.json";
import { FPS, HEIGHT, WIDTH } from "./theme";
import { DialogueEntry, sceneFrames } from "./timeline";
import { sceneRegistry } from "./scenes";

const book = dialogue as Record<string, DialogueEntry>;

// 幕顺序 = sceneRegistry 顺序，须与 lines.json / script.md 幕序一致。
const scenes = sceneRegistry.map(({ id, component }) => ({
  id,
  component,
  frames: sceneFrames(book[id].questionSeconds, book[id].answerSeconds),
}));

const totalFrames = scenes.reduce((sum, scene) => sum + scene.frames, 0);

const Video: React.FC = () => {
  let offset = 0;
  return (
    <>
      {scenes.map((scene) => {
        const from = offset;
        offset += scene.frames;
        const SceneComponent = scene.component;
        return (
          <Sequence key={scene.id} from={from} durationInFrames={scene.frames} premountFor={FPS}>
            <SceneComponent />
          </Sequence>
        );
      })}
    </>
  );
};

export const Root: React.FC = () => (
  <Composition
    id="__COMPOSITION_ID__"
    component={Video}
    durationInFrames={totalFrames}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
  />
);