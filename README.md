# Founder Montage

Turn a folder of early photos, screen recordings and launch footage into a 12.67-second archival edit. An action starts, a wall of memories closes around it, and the same action returns in full view. Three bursts of 100 ms cuts alternate with longer reactions.

![The twelve-photo stack, five archive windows and shot durations](skills/founder-montage/references/timing.svg)

[Open the agent instructions](skills/founder-montage/SKILL.md) · [Read the editing guide](skills/founder-montage/references/edit-map.md) · [Inspect the timeline](skills/founder-montage/assets/timeline.json)

## Give this to an agent

Copy the entire [founder-montage](skills/founder-montage/) folder into your agent’s skills directory. If it reads ordinary files, attach the folder and tell it to start with `SKILL.md`. An agent with no shell can still produce a shot list and editing directions. Rendering needs a local Python environment and FFmpeg.

> Use Founder Montage to turn my clips into a short film about our first working prototype. Open with the first rough test, build the photo stack from our early screenshots, and come back to the same test when it finally works. Use only my footage. Give me a 4:3 MP4 with no added titles. Keep it silent if I haven't provided a soundtrack.

For an agent with GitHub access, send this URL with the prompt and ask it to read the whole folder.

```text
https://github.com/Okediya/founder-montage/tree/main/skills/founder-montage
```

## Try the timing without any footage

Use Python 3.9 or newer and FFmpeg with libx264. On Windows, substitute `py` for `python3` if needed.

```sh
git clone --depth 1 https://github.com/Okediya/founder-montage.git founder-montage
cd founder-montage/skills/founder-montage
python3 -m pip install "Pillow>=9.2"
python3 scripts/montage.py preview ../../../project/timing.mp4
```

The silent preview uses colored slates to show every cut and layer. You can make a shorter portrait preview with `--size 540x960 --seconds 9`.

## Render with your own clips

From the same directory, create a plan alongside the preview. The project folder sits outside the clone so your footage stays separate.

```sh
python3 scripts/montage.py init ../../../project/plan.json
```

Fill the plan’s `file` fields with paths relative to the plan, such as `media/test.mp4`. Set `start` in seconds for each trim. The same video can supply many shots. For automatic matching, add `--media ../../../project/media` to the initial command and name files after their slot IDs, such as `first_face.mp4` and `archive_01.jpg`.

```sh
python3 scripts/montage.py render ../../../project/plan.json ../../../project/film.mp4
```

The default output is 1440 × 1080 H.264 at 30 fps. Use `--size 1080x1920` for portrait. Add an authorized soundtrack with `--audio ../../../project/music.wav`. Clip audio is muted. The renderer runs locally, needs no API key and does not download media. This package includes the timing and composition instructions only. Bring your own footage and sound.
