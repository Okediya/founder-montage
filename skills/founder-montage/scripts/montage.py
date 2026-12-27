import argparse
import json
import math
import os
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "timeline.json"
STILLS = {".png", ".webp", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
MOVIES = {".mov", ".mp4", ".webm", ".mkv", ".avi", ".m4v", ".mpg", ".mpeg"}
FPS = 30


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def items(plan):
    return plan["shots"] + plan["cards"]


def init(args):
    plan = load(TEMPLATE)
    files = {}
    if args.media:
        for path in sorted(args.media.resolve().iterdir()):
            if path.is_file() and path.suffix.lower() in STILLS | MOVIES:
                files.setdefault(path.stem.lower(), []).append(path)
    count = 0
    for item in items(plan):
        paths = files.get(item["id"], [])
        require(len(paths) < 2, f"Ambiguous media for {item['id']}")
        name = ""
        if paths:
            count += 1
            try:
                name = Path(os.path.relpath(paths[0], args.plan.resolve().parent)).as_posix()
            except ValueError:
                name = paths[0].as_posix()
        item.update(file=name, start=0, center=[0.5, 0.5])
    args.plan.parent.mkdir(parents=True, exist_ok=True)
    with args.plan.open("x", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
        f.write("\n")
    print(f"{args.plan} | matched {count}/{len(items(plan))} slots")


def number(x):
    return isinstance(x, (int, float)) and math.isfinite(x)


def schedule(plan, seconds, real):
    shots, cards, end = plan["shots"], plan["cards"], plan["end"]
    require(plan["fps"] == FPS and isinstance(end, int) and end > 0, "Use a positive end frame and 30 fps")
    require(shots and shots[0]["at"] == 0, "First shot must start at 0")
    for group in [shots, cards]:
        starts = [s["at"] for s in group]
        require(all(isinstance(x, int) and 0 <= x < end for x in starts)
                and starts == sorted(set(starts)), "Use unique increasing integer frames for each track")
    if cards:
        require(isinstance(plan["clear"], int) and cards[-1]["at"] < plan["clear"] <= end,
                "Clear the cards after their last entry and by the end")
    ids = set()
    missing = []
    for s in items(plan):
        key = s["id"]
        require(isinstance(key, str) and key and key not in ids, f"Invalid or duplicate id {key}")
        ids.add(key)
        if "box" in s or s in cards:
            x, y, w, h = s["box"]
            require(all(number(v) for v in (x, y, w, h)) and min(x, y) >= 0 and min(w, h) > 0
                    and x + w <= 1.00001 and y + h <= 1.00001, f"{key} box must fit in 0..1")
        cx, cy = s.get("center", [0.5, 0.5])
        require(all(number(v) and 0 <= v <= 1 for v in [cx, cy]), f"Invalid crop center for {key}")
        require(number(s.get("start", 0)) and s.get("start", 0) >= 0, f"Invalid start for {key}")
        if real:
            if not s.get("file") or not Path(s["file"]).is_file():
                missing.append(key)
            elif Path(s["file"]).suffix.lower() not in STILLS | MOVIES:
                raise ValueError(f"Unsupported format for {key}")
    require(not missing, "Missing local media for " + ", ".join(missing))
    times = sorted({s["at"] for s in items(plan)} | {end} | ({plan["clear"]} if cards else set()))
    total = end if seconds is None else round(seconds * FPS)
    require(total >= len(times) - 1, "Requested duration is too short for the number of distinct edits")
    mapping = {}
    last = -1
    for i, t in enumerate(times):
        last = min(total - len(times) + i + 1, max(last + 1, round(t * total / end)))
        mapping[t] = last
    for s in items(plan):
        s["at"] = mapping[s["at"]]
    if cards:
        plan["clear"] = mapping[plan["clear"]]
    plan["end"] = total
    return total


def rectangle(s, size, card=False):
    if "box" not in s:
        return (0, 0), size
    w, h = size
    x, y, a, b = s["box"]
    if w < h:
        ratio = (w / h) / (4 / 3)
        if card:
            y = 0.5 + (y - 0.5) * math.sqrt(ratio)
            b *= math.sqrt(ratio)
        else:
            y += b * (1 - ratio) / 2
            b *= ratio
    left, top = round(x * w), round(y * h)
    return (left, top), (max(2, round((x + a) * w) - left), max(2, round((y + b) * h) - top))


def slate(s, dims, index, card):
    palette = ["#f3b73f", "#a3bcf6", "#f58576", "#79ccb0", "#e6dcbb", "#c4a0e6"]
    w, h = dims
    img = Image.new("RGB", dims, palette[index % len(palette)])
    d = ImageDraw.Draw(img)
    dark = "#161c2b"
    d.rectangle((0, 0, w - 1, h - 1), outline=dark, width=max(1, w // 180))
    if s["id"] == "ignition":
        d.line((w // 2, h * 0.76, w // 2, h * 0.24), fill=dark, width=max(3, w // 40))
        d.polygon([(w * 0.43, h * 0.32), (w * 0.50, h * 0.16), (w * 0.57, h * 0.32)], fill=dark)
        return img
    label = s["id"].replace("_", " ").upper()
    lines = [f"{index+1:02}"] if card else [f"{index+1:02}   /   F{s['at']:03}", label]
    for i, line in enumerate(lines):
        font = ImageFont.load_default()
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", max(9, int(h * 0.2)))
            if font.getlength(line) > w * 0.85:
                font = font.font_variant(size=max(6, int(font.size * w * 0.85 / font.getlength(line))))
        except OSError:
            try:
                font = ImageFont.load_default(size=max(8, int(min(w / (0.8 * len(line)), h * 0.19))))
            except TypeError:
                pass
        box = d.textbbox((0, 0), line, font=font)
        y = h * (0.5 if card else (0.36, 0.62)[i])
        d.text(((w - box[2] - box[0]) / 2, y - (box[3] + box[1]) / 2), line, fill=dark, font=font)
    return img


def decode(s, dims, count):
    file = Path(s["file"]).resolve()
    center = tuple(s.get("center", [0.5, 0.5]))
    if file.suffix.lower() in STILLS:
        with Image.open(file) as src:
            img = ImageOps.exif_transpose(src).convert("RGBA")
            img = ImageOps.fit(img, dims, Image.Resampling.LANCZOS, centering=center)
            base = Image.new("RGB", dims)
            base.paste(img, mask=img.getchannel("A"))
        for _ in range(count):
            yield base
        return
    w, h = dims
    vf = (f"setpts=PTS-STARTPTS,fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
          f"format=rgb24,crop={w}:{h}:(iw-ow)*{center[0]}:(ih-oh)*{center[1]}")
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-threads", "2", "-filter_threads", "2",
           "-protocol_whitelist", "file", "-ss", str(s.get("start", 0)), "-i", str(file),
           "-map", "0:v:0", "-an", "-vf", vf, "-frames:v", str(count), "-f", "rawvideo", "-"]
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        for n in range(count):
            data = proc.stdout.read(w * h * 3)
            require(len(data) == w * h * 3, f"{s['id']} ended after {n}/{count} frames. Use an earlier start or a longer clip")
            yield Image.frombytes("RGB", dims, data)
        require(proc.wait() == 0, f"Decoding failed for {s['id']}")


def frames(plan, size, demo):
    overlays = []
    for i, card in enumerate(plan["cards"]):
        origin, dims = rectangle(card, size, card=True)
        image = slate(card, dims, i, True) if demo else list(decode(card, dims, 1))[0]
        overlays.append((card["at"], image, origin))
    shots = plan["shots"]
    for i, shot in enumerate(shots):
        stop = shots[i + 1]["at"] if i + 1 < len(shots) else plan["end"]
        count = stop - shot["at"]
        origin, dims = rectangle(shot, size)
        pictures = [slate(shot, dims, i, False)] * count if demo else decode(shot, dims, count)
        for frame, img in enumerate(pictures, shot["at"]):
            if dims != size:
                canvas = Image.new("RGB", size)
                canvas.paste(img, origin)
            else:
                canvas = img.copy() if demo or (overlays and frame < plan["clear"]) else img
            if overlays and frame < plan["clear"]:
                for when, tile, pos in overlays:
                    if frame >= when:
                        canvas.paste(tile, pos)
            if demo:
                ImageDraw.Draw(canvas).rectangle((0, size[1] - max(2, size[1] // 100),
                                                  size[0] * (frame + 1) / plan["end"], size[1]), fill="white")
            yield canvas.tobytes()


def encode(args):
    global Image, ImageDraw, ImageFont, ImageOps
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    require(shutil.which("ffmpeg"), "Install FFmpeg with libx264 and put ffmpeg on PATH")
    output = args.output.resolve()
    require(output.suffix.lower() == ".mp4", "Choose an .mp4 output")
    require(not output.exists(), f"Output already exists: {output}")
    w, h = (int(v) for v in args.size.lower().split("x"))
    require(all(v % 2 == 0 and 128 <= v <= 8192 for v in (w, h)), "Use even dimensions from 128 to 8192")
    if args.audio:
        args.audio = args.audio.resolve()
        require(args.audio.is_file(), "Audio file missing")
    require(number(args.audio_in) and args.audio_in >= 0 and (args.audio or not args.audio_in),
            "Use --audio-in with --audio and a nonnegative offset")
    plan = load(args.plan)
    demo = args.action == "preview"
    if not demo:
        for s in items(plan):
            if s.get("file"):
                s["file"] = str((args.plan.resolve().parent / s["file"]).resolve())
    total = schedule(plan, args.seconds, not demo)
    output.parent.mkdir(parents=True, exist_ok=True)
    base = ["ffmpeg", "-v", "error", "-nostdin"]
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        result = Path(temp) / "picture.mp4"
        cmd = base + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                      "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "4", "-preset", "veryfast",
                      "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(result)]
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            for frame in frames(plan, (w, h), demo):
                proc.stdin.write(frame)
            proc.stdin.close()
            require(proc.wait() == 0, "Picture encoding failed")
        if args.audio:
            muxed = Path(temp) / "mix.mp4"
            mux = base + ["-i", str(result), "-protocol_whitelist", "file", "-ss", str(args.audio_in),
                          "-i", str(args.audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                          "-af", "asetpts=PTS-STARTPTS,apad", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                          "-t", f"{total / FPS:.8f}", "-map_metadata", "-1", "-movflags", "+faststart", str(muxed)]
            sp.run(mux, check=True)
            result = muxed
        result.replace(output)
    print(f"{output} | {w}x{h} | {total} frames at {FPS} fps | {total / FPS:.3f}s | "
          + ("external audio" if args.audio else "silent"))


def main():
    cli = argparse.ArgumentParser(description="Assemble a hard-cut archival montage from local media")
    subs = cli.add_subparsers(dest="action", required=True)
    new = subs.add_parser("init", help="Create an editable plan, optionally matching file stems to slot IDs")
    new.add_argument("plan", type=Path)
    new.add_argument("--media", type=Path)
    for action, default in [("preview", "960x720"), ("render", "1440x1080")]:
        command = subs.add_parser(action)
        if action == "preview":
            command.add_argument("--plan", type=Path, default=TEMPLATE)
        else:
            command.add_argument("plan", type=Path)
        command.add_argument("output", type=Path)
        command.add_argument("--size", default=default, help=f"Even WIDTHxHEIGHT, default {default}")
        command.add_argument("--seconds", type=float, help="Retime all edits, keeping every event")
        command.add_argument("--audio", type=Path, help="Use only this local audio track")
        command.add_argument("--audio-in", type=float, default=0.0, help="Skip this many seconds of audio")
    args = cli.parse_args()
    if args.action == "init":
        init(args)
    else:
        encode(args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, ImportError, sp.CalledProcessError, OverflowError) as error:
        sys.exit(f"montage: {error}")
