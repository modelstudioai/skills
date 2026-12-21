import type React from "react";
import { ExampleScene } from "./ExampleScene";

// 每新增一幕：写 scenes/XxxScene.tsx 并在此登记，id 与 lines.json / dialogue.json 一致。
export const sceneRegistry: { id: string; component: React.FC }[] = [
  { id: "s1", component: ExampleScene },
];