// ffprobe 实测配音时长 -> src/dialogue.json + boundaries.json（复核基准）。
// 约定：本文件导入了 child_process，因此全文都不要写模板字符串插值（反引号包 ${}）。
// SkillSpector 的 static_patterns_tool_misuse 分析器遇到「child_process 导入 + 模板字符串」
// 会放弃解析整个文件并标成 partial；该文件被 SKILL.md 引用时即报 HIGH AE1，Tier1 直接失败。
// 改用 + 拼接即可完整解析（已实测）。
// 时间轴契约与 template/src/theme.ts + timeline.ts 保持一致：FPS/LEAD/GAP/TAIL。
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const FPS = 30;
const LEAD = 0.4;
const GAP = 0.3;
const TAIL = 0.7;
const CHARS_PER_SECOND = 4.8;

const args = process.argv.slice(2);
const readFlag = (name) => {
  const index = args.indexOf(name);
  return index >= 0 ? args[index + 1] : undefined;
};
const project = readFlag("--project");
if (!project) {
  console.error("usage: build-dialogue.mjs --project <dir> [--rate r] [--lines f]");
  process.exit(2);
}
const linesPath = readFlag("--lines") ?? path.join(project, "lines.json");
const metaPath = path.join(project, "tts-meta.json");
let rate = Number(readFlag("--rate") ?? NaN);
if (!Number.isFinite(rate)) {
  try {
    rate = Number(JSON.parse(readFileSync(metaPath, "utf8")).rate);
  } catch {
    rate = 1.0;
  }
}
if (!Number.isFinite(rate) || rate <= 0) rate = 1.0;

const lines = JSON.parse(readFileSync(linesPath, "utf8"));
const audioDir = path.join(project, "public", "audio");
const missingAudio = [];
// 缺文件不再静默算成 0 秒：记录下来，末尾统一报错退出，避免拿旧/缺配音渲染。
const probeSeconds = (file) => {
  if (!existsSync(file)) {
    missingAudio.push(file);
    return 0;
  }
  return Number(
    execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file])
      .toString()
      .trim(),
  );
};
const round3 = (value) => Number(value.toFixed(3));
// 量一条配音「内部」的停顿（≥0.3s）。这才是听感发碎的真实指标：
// 它与幕结构无关，拆幕只会把停顿从幕内挪到幕间，总量不变（实测 14 → 15）。
const probePauses = (file) => {
  if (!existsSync(file)) return { count: 0, seconds: 0 };
  const r = spawnSync("ffmpeg", ["-hide_banner", "-nostats", "-i", file,
    "-af", "silencedetect=noise=-35dB:d=0.3", "-f", "null", "-"], { encoding: "utf8" });
  const hits = String(r.stderr || "").match(/silence_duration: ([\d.]+)/g) || [];
  let seconds = 0;
  for (const hit of hits) seconds += Number(hit.split(" ")[1]);
  return { count: hits.length, seconds: Number(seconds.toFixed(3)) };
};
// 预估秒：中文按字、英文/数字按词折半计字，除以 4.8×rate。answerScale 仅作诊断；幕节拍用 start + 比例 × 实测答秒。
const estimateSeconds = (text, speechRate) => {
  const cjkCount = (text.match(/[一-鿿　-〿＀-￯]/g) || []).length;
  const wordCount = (text.match(/[A-Za-z0-9_.-]+/g) || []).length;
  return (cjkCount + wordCount * 0.5) / (CHARS_PER_SECOND * speechRate);
};
const gapOf = (questionSeconds) => (questionSeconds > 0 ? GAP : 0);

const dialogue = {};
const boundaryScenes = [];
let offset = 0;
const lineReport = [];
for (const scene of lines.scenes) {
  if (scene.lines.length < 1 || scene.lines.length > 2) {
    console.error("scene " + scene.id + ": lines must be 1 (narration) or 2 (dialogue)");
    process.exit(2);
  }
  const isDialogue = scene.lines.length === 2;
  const questionLine = isDialogue ? scene.lines[0] : null;
  const answerLine = scene.lines[scene.lines.length - 1];
  const answerIndex = isDialogue ? "1" : "0";
  const questionFile = path.join(audioDir, scene.id + "-0.wav");
  const answerFile = path.join(audioDir, scene.id + "-" + answerIndex + ".wav");
  const questionSeconds = isDialogue ? round3(probeSeconds(questionFile)) : 0;
  const answerSeconds = round3(probeSeconds(answerFile));
  const answerPauses = probePauses(answerFile);
  const questionPauses = isDialogue ? probePauses(questionFile) : { count: 0, seconds: 0 };
  const estimated = estimateSeconds(answerLine.text, rate);
  const answerScale = Number((answerSeconds / estimated).toFixed(4));
  dialogue[scene.id] = {
    question: questionLine ? questionLine.text : "",
    answer: answerLine.text,
    questionRole: questionLine ? questionLine.role : "",
    answerRole: answerLine.role,
    questionSeconds,
    answerSeconds,
    answerScale,
    answerPauses: answerPauses.count,
    answerPauseSeconds: answerPauses.seconds,
  };
  const gap = gapOf(questionSeconds);
  const frames = Math.ceil((LEAD + questionSeconds + gap + answerSeconds + TAIL) * FPS);
  const startSeconds = round3(offset / FPS);
  const endSeconds = round3((offset + frames) / FPS);
  const answerAudioStart = round3(startSeconds + LEAD + questionSeconds + gap);
  const answerAudioEnd = round3(answerAudioStart + answerSeconds);
  const silenceWindows = [
    { kind: "lead", start: startSeconds, end: round3(startSeconds + LEAD) },
  ];
  if (isDialogue) {
    silenceWindows.push({
      kind: "gap",
      start: round3(startSeconds + LEAD + questionSeconds),
      end: answerAudioStart,
    });
  }
  silenceWindows.push({ kind: "tail", start: answerAudioEnd, end: endSeconds });
  boundaryScenes.push({
    id: scene.id,
    title: scene.title,
    frameOffset: offset,
    frames,
    startSeconds,
    endSeconds,
    questionSeconds,
    answerSeconds,
    silenceWindows,
    answerPauses: answerPauses.count,
    answerPauseSeconds: answerPauses.seconds,
  });
  lineReport.push({
    id: scene.id + "-" + answerIndex,
    pauses: answerPauses.count + questionPauses.count,
    seconds: Number((answerPauses.seconds + questionPauses.seconds).toFixed(2)),
    speech: Number((answerSeconds + questionSeconds).toFixed(2)),
    chars: answerLine.text.length,
  });
  offset += frames;
  console.log(
    "scene " + scene.id + " q=" + questionSeconds + "s a=" + answerSeconds + "s scale=" + answerScale +
      " pauses=" + (answerPauses.count + questionPauses.count) +
      " frames=" + frames + " [" + startSeconds + ", " + endSeconds + "]",
  );
}

if (missingAudio.length) {
  console.error("missing audio for " + missingAudio.length + " line(s):");
  for (const file of missingAudio) console.error("  " + file);
  console.error("run scripts/synth-dialogue.sh first, or --force to re-synthesise stale lines");
  process.exit(2);
}

writeFileSync(path.join(project, "src", "dialogue.json"), JSON.stringify(dialogue, null, 2) + "\n");
writeFileSync(
  path.join(project, "boundaries.json"),
  JSON.stringify(
    { fps: FPS, totalFrames: offset, totalSeconds: round3(offset / FPS), scenes: boundaryScenes },
    null,
    2,
  ) + "\n",
);
console.log("total " + offset + " frames = " + round3(offset / FPS) + "s; wrote src/dialogue.json + boundaries.json");

// 停顿密度报告：决定听感的是「每条配音内部」的停顿，不是幕数。
// 实测：把长句拆成两幕，全片内部停顿 14 → 15（没改善，只是挪到幕间）；
//      把 s2 那句从 7 个「，。；」压到 3 个，同一行 5 → 2。所以改写压缩小句才是杠杆。
const totalPauses = lineReport.reduce((sum, row) => sum + row.pauses, 0);
const totalPauseSeconds = Number(lineReport.reduce((sum, row) => sum + row.seconds, 0).toFixed(2));
const totalSpeech = Number(lineReport.reduce((sum, row) => sum + row.speech, 0).toFixed(2));
const density = totalSpeech > 0 ? Number(((totalPauses / totalSpeech) * 10).toFixed(2)) : 0;
console.log("PAUSE_DENSITY in-line pauses=" + totalPauses + " seconds=" + totalPauseSeconds +
  " speech=" + totalSpeech + "s per10s=" + density);
const choppy = lineReport.filter((row) => row.pauses >= 3).sort((a, b) => b.pauses - a.pauses);
if (choppy.length) {
  console.log("CHOPPY_LINES rewrite these (merge clauses, move enumerations into the visuals):");
  for (const row of choppy) {
    console.log("  " + row.id + " pauses=" + row.pauses + " (" + row.seconds + "s) chars=" + row.chars);
  }
} else {
  console.log("CHOPPY_LINES none (every line <= 2 in-line pauses)");
}
