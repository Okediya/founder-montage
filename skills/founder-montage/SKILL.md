---
name: founder-montage
description: Edit stills, screen recordings and footage into a rapid archival montage with a cascading photo collage, jump cuts, floating clips on black, beat-synced bursts and reaction holds. Use for founder edits, startup launch reels, then-and-now transformations, sports or maker highlights, and requests to recreate this fast documentary editing style with new material. Includes an offline timing preview, shot plan and MP4 renderer.
---

# Founder Montage

Cut a short story about the distance between a first attempt and a real result. Open on a person, hint at the payoff, bury a moving image under memories, then bring that same motion back uncovered. Finish while something is still moving.

## Choose the deliverable

- For an edit, inspect the supplied media and produce the video when possible. Use a numbered timing preview if the user wants a draft or has supplied no usable media. Label it as a timing study.
- For an editor, text-only agent or planning request, deliver a timed shot list, crop directions, sound cues and any missing assets. Use the table below without requiring Python or the original reference.
- Work in a separate project folder. Resolve bundled paths relative to this file. Keep source media and personal details out of shared templates.

## Build the sequence

Use 30 fps, a 4:3 canvas and 380 frames (12.667 seconds) as the baseline. Frame numbers are zero-based. A cut belongs to the incoming shot. The [edit map](references/edit-map.md) covers shot selection, adaptations, sound and checks. The [timeline](assets/timeline.json) has every slot, cue and rectangle.

| Frames | Picture | Rhythm |
| --- | --- | --- |
| 0–21 | Face mid-sentence, first workspace, glimpse of a win | 6, 7, 9 frames |
| 22–53 | Centered action under 12 accumulating photos | Start clean. Build down the left edge, cross the bottom and climb the right. Clear everything on 54. |
| 54–74 | One incredulous face, then the group | Give the reaction 12 frames and the wide 9. |
| 75–92 | Stage, outside, two events, conversation, old office | Six images, 3 frames each |
| 93–120 | Detail of the work, interview, early interface | Reset with a 15-frame hold, then 6 and 7. |
| 121–152 | Five single windows on pure black | Jump between positions for 6, 5, 6, 6 and 9 frames. |
| 153–179 | Full-screen crowd, then wider room | Expand sharply out of black. |
| 180–200 | Evidence of the early work | Seven images, 3 frames each |
| 201–257 | Applause, return to the opening action, witnesses, reverse angles | Let the action play without cards this time. |
| 258–296 | Big reaction, silhouettes, control room, mechanism | Hold for 18 frames, then narrow attention to a working part. |
| 297–314 | Hands, speaker, collaborators, gesture, room, greeting | Six images, 3 frames each |
| 315–379 | Early voice, upward glance, walk, win, origin, flyby | Tighten the ending with 15, 15, 12, 9, 7 and 7 frames. |

Pick the real result and the matching early moment first. Find a recurring action that can occupy frames 22 and 217. Assign the rest by visual function. Replace the suggested subject wherever needed. Avoid implying a fabricated milestone, endorsement or audience. Use material the user can use.

Keep native color, period changes, hard edges and uneven camera quality. Default to straight cuts with no titles, added logos, transitions or end slate. Use one cleared audio bed and mute clip sound unless directed otherwise. Line up the major returns with accents in the actual track. Never assume a specific song or tempo.

## Make the edit

Run these examples from the skill folder with Python 3.9+, Pillow 9.2+ and FFmpeg with libx264 on PATH. Use `python` or `py` where appropriate. The example writes to a sibling project directory. Substitute real project paths.

```sh
python3 scripts/montage.py preview ../edit/timing.mp4
python3 scripts/montage.py init ../edit/plan.json --media ../edit/media
python3 scripts/montage.py preview ../edit/check.mp4 --plan ../edit/plan.json --size 540x960 --seconds 9
python3 scripts/montage.py render ../edit/plan.json ../edit/final.mp4 --audio ../edit/track.wav --audio-in 0.4
```

1. Omit `--media` to create an empty plan. Otherwise match local filenames such as `first_face.mp4` or `archive_01.jpg` by stem. Inspect unmatched shots. Fill each `file` in the plan, reuse different trims of long takes or remove surplus entries. Preserve the first shot at frame 0.
2. Set `start` in source seconds and `center` to the crop bias. Use `[0.5, 0.5]` for the middle, `[0, 0]` for the top left. File paths are relative to the plan. See the [field guide](references/edit-map.md#plan-fields).
3. Preview shows colored timing slates only. For a real draft, run `render` with `--size 640x480`. Omit audio for silence. Repeat any size, duration and audio flags on the final render. Outputs must be new filenames.
4. Watch at full speed, then inspect the collage, all inset cuts, the three bursts and the final frame. Verify duration, frame count, crops, audio and visual claims. Deliver the requested result and identify any substitutions, silence or unfinished material.
