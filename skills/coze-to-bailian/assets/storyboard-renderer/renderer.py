"""Independent storyboard renderer: VideoGenerate query + ffmpeg, no generation.

HTTP MCP tools: submit_render(shots_json, idempotency_key), get_render(render_id).
Each shot needs audio_url, caption and exactly one of task_id/video_url.
"""
import ast
import hashlib
import hmac
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import threading
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit, urlunsplit, parse_qs
from urllib.request import Request, build_opener, HTTPRedirectHandler
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

# Workspace may be changed only by the operator's env.
VIDEO_MCP = ""  # Operator must configure the actual service endpoint; no source account is bundled.
MEDIA_HOSTS = {"dashscope-result-bj.oss-cn-beijing.aliyuncs.com", "dashscope-a717.oss-accelerate.aliyuncs.com"}
MAX_DOWNLOAD = 256 * 1024 * 1024
MAX_BODY = 1024 * 1024
MAX_SHOTS = 20


class RenderError(Exception):
    pass


def atomic(path, value):
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8") as f:
        os.chmod(temp, 0o600)
        json.dump(value, f, ensure_ascii=False, indent=2)
    os.replace(temp, path)


def media_url(value, check_dns=True):
    if not isinstance(value, str) or len(value) > 8192:
        raise RenderError("invalid_media_url")
    p = urlsplit(value)
    # Real TTS HTTP URLs are upgraded on this exact official host; signed query
    # bytes are unchanged. The TLS download still has to pass, without fallback.
    if p.scheme == "http" and p.netloc == "dashscope-result-bj.oss-cn-beijing.aliyuncs.com":
        p = p._replace(scheme="https")
    allowed = MEDIA_HOSTS | set(filter(None, os.environ.get("RENDER_MEDIA_HOSTS", "").split(",")))
    if p.scheme != "https" or p.hostname not in allowed or p.username or p.password or p.port not in (None, 443) or p.fragment:
        raise RenderError("media_host_or_scheme_not_allowed")
    if check_dns:
        addresses = socket.getaddrinfo(p.hostname, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(x[4][0]).is_global for x in addresses):
            raise RenderError("non_public_media_address")
    return urlunsplit(p)


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, media_url(newurl))


def download(url, path):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return
    url = media_url(url)
    temp = path.with_suffix(path.suffix + ".part")
    try:
        with build_opener(SafeRedirect()).open(Request(url), timeout=60) as response, open(temp, "wb") as out:
            os.chmod(temp, 0o600)
            if int(response.headers.get("Content-Length", 0)) > MAX_DOWNLOAD:
                raise RenderError("media_too_large")
            total = 0
            while chunk := response.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_DOWNLOAD:
                    raise RenderError("media_too_large")
                out.write(chunk)
        if not total:
            raise RenderError("empty_media")
        os.replace(temp, path)
    except HTTPError as e:
        raise RenderError("media_download_http_" + str(e.code)) from None
    finally:
        if temp.exists():
            temp.unlink()


def run(args, cwd, label):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=600)
    if r.returncode:
        log = Path(cwd) / (label + ".stderr.txt")
        log.write_text(r.stderr[-16000:])
        log.chmod(0o600)
        raise RenderError(label + "_failed")
    return r.stdout


def probe(path):
    return json.loads(run([os.environ.get("FFPROBE", "ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], path.parent, "ffprobe"))


def subtitle_png(text, path, width, height):
    font_path = os.environ.get("RENDER_FONT", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    canvas = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(canvas)
    for size in range(max(18, width // 23), 13, -1):
        font = ImageFont.truetype(font_path, size)
        lines, line = [], ""
        for char in text:
            if draw.textlength(line + char, font=font) > width * .88:
                lines.append(line)
                line = char
            else:
                line += char
        if line:
            lines.append(line)
        if len(lines) <= 3:
            break
    if len(lines) > 3:
        raise RenderError("caption_exceeds_three_lines")
    spacing = size + 8
    y = height - max(24, height // 18) - len(lines) * spacing
    draw.rounded_rectangle((width * .035, y - 8, width * .965, y + len(lines) * spacing + 4), radius=10, fill=(0, 0, 0, 150))
    for line in lines:
        x = (width - draw.textlength(line, font=font)) / 2
        draw.text((x, y), line, font=font, fill="white", stroke_width=1, stroke_fill="black")
        y += spacing
    canvas.save(path)


def srt_time(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def validate_payload(shots_json, idempotency_key):
    if not isinstance(idempotency_key, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", idempotency_key):
        raise RenderError("invalid_idempotency_key")
    if not isinstance(shots_json, str) or len(shots_json.encode()) > MAX_BODY:
        raise RenderError("invalid_shots_json")
    shots = json.loads(shots_json)
    if not isinstance(shots, list) or not 1 <= len(shots) <= MAX_SHOTS:
        raise RenderError("requires_one_to_twenty_shots")
    cleaned = []
    for shot in shots:
        if not isinstance(shot, dict) or set(shot) - {"caption", "audio_url", "task_id", "video_url"}:
            raise RenderError("invalid_shot_fields")
        caption = shot.get("caption")
        if not isinstance(caption, str) or not caption.strip() or len(caption) > 200 or any(ord(c) < 32 for c in caption):
            raise RenderError("invalid_caption")
        if bool(shot.get("task_id")) == bool(shot.get("video_url")):
            raise RenderError("requires_exactly_one_video_source")
        s = {"caption": caption, "audio_url": media_url(shot.get("audio_url"), False)}
        if shot.get("video_url"):
            s["video_url"] = media_url(shot["video_url"], False)
        else:
            if not isinstance(shot["task_id"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", shot["task_id"]):
                raise RenderError("invalid_video_task_id")
            s["task_id"] = shot["task_id"]
        cleaned.append(s)
    return {"shots": cleaned, "idempotency_key": idempotency_key}


def unwrap_tool(value):
    if value.get("error"):
        raise RenderError("video_rpc_failed")
    r = value.get("result", value)
    if r.get("isError"):
        raise RenderError("video_tool_failed")
    texts = [x["text"] for x in r.get("content", []) if x.get("type") == "text"]
    if len(texts) != 1:
        raise RenderError("unexpected_video_tool_response")
    try:
        return json.loads(texts[0])
    except ValueError:
        return ast.literal_eval(texts[0])


def query_video(task_id):
    """Native MCP HTTP query; tool response contract verified on real tasks."""
    endpoint = os.environ.get("VIDEO_MCP_URL", VIDEO_MCP)
    if not endpoint:
        raise RenderError("video_query_endpoint_not_configured")
    key = os.environ.get("DASHSCOPE_API_KEY")
    if not key:
        raise RenderError("missing_video_query_credential")
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    def rpc(body):
        try:
            with build_opener().open(Request(endpoint, json.dumps(body).encode(), headers), timeout=60) as response:
                if response.headers.get("Mcp-Session-Id"):
                    headers["Mcp-Session-Id"] = response.headers["Mcp-Session-Id"]
                raw = response.read(MAX_BODY).decode()
                if response.headers.get("Content-Type", "").startswith("text/event-stream"):
                    messages = [json.loads(line[5:].strip()) for line in raw.splitlines() if line.startswith("data:")]
                    return next(x for x in messages if x.get("id") == body["id"])
                return json.loads(raw)
        except HTTPError as e:
            raise RenderError("video_query_http_" + str(e.code)) from None
    init = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "storyboard-renderer", "version": "1.0.0"}}})
    if init.get("error"):
        raise RenderError("video_mcp_initialize_failed")
    headers["MCP-Protocol-Version"] = init["result"]["protocolVersion"]
    r = unwrap_tool(rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "bailian_text_to_video_fetch_result", "arguments": {"task_id": task_id}}}))
    if not isinstance(r, dict) or r.get("task_id") != task_id:
        raise RenderError("video_task_identity_mismatch")
    status = r.get("task_status")
    if status in ("PENDING", "RUNNING", "QUEUED", "SUBMITTED", "PROCESSING"):
        return None
    if status != "SUCCEEDED" or not r.get("video_url"):
        raise RenderError("video_task_failed_or_unknown_status")
    return media_url(r["video_url"])


class Engine:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lock = threading.RLock()
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.active = set()

    def state_path(self, job_id):
        if not isinstance(job_id, str) or not re.fullmatch(r"[a-f0-9]{32}", job_id):
            raise RenderError("invalid_render_id")
        return self.root / job_id / "state.json"

    def submit(self, shots_json, idempotency_key, start=True):
        payload = validate_payload(shots_json, idempotency_key)
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode()).hexdigest()
        job_id = hashlib.sha256(idempotency_key.encode()).hexdigest()[:32]
        with self.lock:
            path = self.state_path(job_id)
            if path.exists():
                if json.loads(path.read_text())["input_hash"] != digest:
                    raise RenderError("idempotency_key_conflicts_with_input")
            else:
                if sum(1 for _ in self.root.glob("*/state.json")) >= int(os.environ.get("RENDER_MAX_JOBS", "1000")):
                    raise RenderError("render_storage_job_limit")
                path.parent.mkdir(mode=0o700)
                atomic(path, {"render_id": job_id, "input_hash": digest, "input": payload, "status": "QUEUED", "created_at": time.time(), "resolved_urls": {}})
            if start:
                self.schedule(job_id)
        return self.get(job_id)

    def schedule(self, job_id):
        with self.lock:
            state = json.loads(self.state_path(job_id).read_text())
            if job_id not in self.active and state["status"] not in ("SUCCEEDED", "FAILED"):
                self.active.add(job_id)
                self.pool.submit(self.render, job_id)

    def get(self, job_id):
        with self.lock:
            path = self.state_path(job_id)
            if not path.exists():
                raise RenderError("render_not_found")
            s = json.loads(path.read_text())
        keys = ("render_id", "status", "error", "duration", "scene_count", "caption_alignment")
        return {k: s[k] for k in keys if k in s}

    def render(self, job_id):
        path = self.state_path(job_id)
        work = path.parent
        state = json.loads(path.read_text())
        try:
            shots = state["input"]["shots"]
            while True:
                waiting = False
                for i, shot in enumerate(shots):
                    if str(i) not in state["resolved_urls"]:
                        url = shot.get("video_url") or query_video(shot["task_id"])
                        if url:
                            state["resolved_urls"][str(i)] = url
                        else:
                            waiting = True
                state["status"] = "AWAITING_VIDEO" if waiting else "RENDERING"
                atomic(path, state)
                if not waiting:
                    break
                if time.time() - state["created_at"] > 2700:
                    raise RenderError("video_query_deadline_exceeded")
                time.sleep(25)
            width, height, fps = 640, 480, 25
            offset, timeline = 0., []
            ffmpeg = os.environ.get("FFMPEG", "ffmpeg")
            for i, shot in enumerate(shots):
                video, audio = work / f"video-{i}.mp4", work / f"audio-{i}.wav"
                download(state["resolved_urls"][str(i)], video)
                download(shot["audio_url"], audio)
                v, a = probe(video), probe(audio)
                if not any(s["codec_type"] == "video" for s in v["streams"]) or not any(s["codec_type"] == "audio" for s in a["streams"]):
                    raise RenderError("missing_video_or_audio_stream")
                seconds = float(a["format"]["duration"])
                if not .1 <= seconds <= 60:
                    raise RenderError("narration_duration_out_of_range")
                duration = math.ceil(seconds * fps) / fps
                video_seconds = float(v["format"]["duration"])
                if not .1 <= video_seconds <= 60:
                    raise RenderError("video_duration_out_of_range")
                if offset + duration > 300:
                    raise RenderError("total_duration_exceeds_five_minutes")
                png = work / f"caption-{i}.png"
                subtitle_png(shot["caption"], png, width, height)
                # Keep original motion speed. Trim a long video, or hold the last
                # frame if narration is longer. No speech is truncated.
                filters = f"[0:v]scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},tpad=stop_mode=clone:stop_duration=60[v];[v][2:v]overlay=0:0:shortest=1[outv];[1:a]aresample=48000,apad[outa]"
                run([ffmpeg, "-y", "-v", "error", "-i", video.name, "-i", audio.name, "-loop", "1", "-i", png.name, "-filter_complex", filters, "-map", "[outv]", "-map", "[outa]", "-t", str(duration), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", "-threads", "2", f"segment-{i}.mkv"], work, f"segment-{i}")
                timeline.append({"index": i, "start": offset, "end": offset + duration, "audio_duration": seconds, "source_video_duration": video_seconds, "caption": shot["caption"]})
                offset += duration
            (work / "concat.txt").write_text("".join(f"file 'segment-{i}.mkv'\n" for i in range(len(shots))))
            (work / "subtitles.srt").write_text("\n".join(f"{i+1}\n{srt_time(x['start'])} --> {srt_time(x['end'])}\n{x['caption']}\n" for i, x in enumerate(timeline)), encoding="utf-8")
            run([ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "1", "-i", "concat.txt", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", "final.mp4"], work, "concat")
            run([ffmpeg, "-y", "-v", "error", "-i", "final.mp4", "-vn", "-c:a", "pcm_s16le", "narration.wav"], work, "narration")
            final_probe = probe(work / "final.mp4")
            if abs(float(final_probe["format"]["duration"]) - offset) > .15 or not any(s["codec_type"] == "audio" for s in final_probe["streams"]):
                raise RenderError("final_duration_or_audio_verification_failed")
            atomic(work / "verification.json", {"timeline": timeline, "ffprobe": final_probe, "caption_alignment": "per_scene_audio_duration", "speech_truncated": False})
            state.update(status="SUCCEEDED", duration=offset, scene_count=len(shots), caption_alignment="per_scene_audio_duration")
        except Exception as e:
            # No remote URL, bearer credential or arbitrary exception text is
            # returned to callers. Preserve only a safe diagnostic code.
            state.update(status="FAILED", error=str(e) if isinstance(e, RenderError) else type(e).__name__)
        finally:
            atomic(path, state)
            with self.lock:
                self.active.discard(job_id)


TOOLS = [
    {"name": "submit_render", "description": "按分镜顺序合成已有视频任务或视频URL、逐段配音和字幕；同幂等键同输入复用，不生成素材。", "inputSchema": {"type": "object", "required": ["shots_json", "idempotency_key"], "additionalProperties": False, "properties": {"shots_json": {"type": "string", "description": "1–20个对象的JSON数组，每项caption、audio_url及task_id/video_url二选一"}, "idempotency_key": {"type": "string", "description": "同一业务任务固定键；相同键不同输入拒绝"}}}},
    {"name": "get_render", "description": "仅查询已提交合成任务，成功返回带配音字幕的MP4、SRT及音频下载URL。", "inputSchema": {"type": "object", "required": ["render_id"], "additionalProperties": False, "properties": {"render_id": {"type": "string"}}}},
]


def handler(engine, token, base):
    def artifact(job_id, filename):
        expiry = int(time.time()) + 86400
        message = f"{job_id}/{filename}:{expiry}"
        signature = hmac.new(token.encode(), message.encode(), hashlib.sha256).hexdigest()
        return f"{base}/files/{job_id}/{filename}?expires={expiry}&sig={signature}"

    def result(job_id):
        value = engine.get(job_id)
        if value["status"] == "SUCCEEDED":
            value.update(video_url=artifact(job_id, "final.mp4"), subtitle_url=artifact(job_id, "subtitles.srt"), audio_url=artifact(job_id, "narration.wav"))
        return value

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Signed media URLs and bearer headers never enter access logs.

        def reply(self, code, value):
            raw = json.dumps(value, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def authorized(self):
            return hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + token)

        def do_POST(self):
            if self.path != "/mcp":
                return self.reply(404, {"error": "not_found"})
            if not self.authorized():
                return self.reply(401, {"error": "unauthorized"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 1 <= length <= MAX_BODY:
                    return self.reply(413, {"error": "invalid_request_size"})
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    return self.reply(400, {"error": "invalid_request"})
                rid, method = body.get("id"), body.get("method")
                if "id" not in body:
                    self.send_response(202)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                if method == "initialize":
                    r = {"protocolVersion": body.get("params", {}).get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}}, "serverInfo": {"name": "storyboard-renderer", "version": "1.0.0"}}
                elif method == "ping":
                    r = {}
                elif method == "tools/list":
                    r = {"tools": TOOLS}
                elif method == "tools/call":
                    p = body["params"]
                    args = p.get("arguments", {})
                    try:
                        if p["name"] == "submit_render":
                            value = engine.submit(**args)
                            value = result(value["render_id"])
                        elif p["name"] == "get_render":
                            if set(args) != {"render_id"}:
                                raise RenderError("invalid_query_arguments")
                            value = result(args["render_id"])
                        else:
                            raise RenderError("unknown_tool")
                        r = {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False)}], "isError": False}
                    except (RenderError, ValueError, TypeError) as e:
                        r = {"content": [{"type": "text", "text": json.dumps({"error": str(e) if isinstance(e, RenderError) else "invalid_arguments"})}], "isError": True}
                else:
                    return self.reply(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}})
                self.reply(200, {"jsonrpc": "2.0", "id": rid, "result": r})
            except (ValueError, KeyError, TypeError):
                self.reply(400, {"error": "invalid_request"})

        def do_GET(self):
            p = urlsplit(self.path)
            if p.path == "/health":
                return self.reply(200, {"ok": True})
            match = re.fullmatch(r"/files/([a-f0-9]{32})/(final\.mp4|subtitles\.srt|narration\.wav)", p.path)
            if not match:
                return self.reply(404, {"error": "not_found"})
            job_id, filename = match.groups()
            query = parse_qs(p.query)
            try:
                expiry = int(query["expires"][0])
                signature = hmac.new(token.encode(), f"{job_id}/{filename}:{expiry}".encode(), hashlib.sha256).hexdigest()
                if expiry < time.time() or not hmac.compare_digest(signature, query["sig"][0]):
                    return self.reply(403, {"error": "invalid_download_ticket"})
                if engine.get(job_id)["status"] != "SUCCEEDED":
                    return self.reply(409, {"error": "render_not_ready"})
                path = engine.state_path(job_id).parent / filename
                length, start, end = path.stat().st_size, 0, path.stat().st_size - 1
                ranged = self.headers.get("Range")
                if ranged:
                    m = re.fullmatch(r"bytes=(\d+)-(\d*)", ranged)
                    if not m:
                        return self.reply(416, {"error": "invalid_range"})
                    start, end = int(m[1]), min(int(m[2]) if m[2] else end, end)
                    if start > end:
                        return self.reply(416, {"error": "invalid_range"})
                self.send_response(206 if ranged else 200)
                self.send_header("Content-Type", {"final.mp4": "video/mp4", "subtitles.srt": "application/x-subrip", "narration.wav": "audio/wav"}[filename])
                self.send_header("Content-Length", str(end - start + 1))
                self.send_header("Accept-Ranges", "bytes")
                if ranged:
                    self.send_header("Content-Range", f"bytes {start}-{end}/{length}")
                self.end_headers()
                with open(path, "rb") as f:
                    f.seek(start)
                    remaining = end - start + 1
                    while remaining:
                        chunk = f.read(min(1024 * 1024, remaining))
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            except (KeyError, ValueError, RenderError):
                self.reply(403, {"error": "invalid_download_ticket"})
    return Handler


def main():
    token = os.environ.get("RENDER_TOKEN", "")
    if len(token) < 24:
        raise SystemExit("RENDER_TOKEN of at least 24 characters is required")
    bind = os.environ.get("RENDER_BIND", "127.0.0.1")
    port = int(os.environ.get("PORT", "8099"))
    base = os.environ.get("RENDER_PUBLIC_BASE_URL", f"http://127.0.0.1:{port}").rstrip("/")
    if bind not in ("127.0.0.1", "::1") and not base.startswith("https://"):
        raise SystemExit("External binding requires a public HTTPS base URL and TLS reverse proxy")
    engine = Engine(os.environ.get("RENDER_DATA_DIR", "./data"))
    # One process per data directory; deployment uses a single persistent volume.
    import fcntl
    lockfile = open(engine.root / ".process.lock", "a")
    fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for state in engine.root.glob("*/state.json"):
        engine.schedule(state.parent.name)
    ThreadingHTTPServer((bind, port), handler(engine, token, base)).serve_forever()


if __name__ == "__main__":
    main()
