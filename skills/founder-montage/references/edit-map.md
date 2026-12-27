# Editorial field guide

![A frame-accurate strip showing the three clusters of short cuts, the photo stack and the five floating windows](timing.svg)

## Pick shots that will read at speed

Find a visual question and its answer before filling the timeline. An example is a worn notebook sketch followed by a product in someone’s hand. Give the fast slots pictures that can be understood as silhouettes. Reserve small hand movements, changing expressions and working mechanisms for the longer holds. At 0.1 seconds, viewers can recognize a face or a gesture. They cannot read instructions.

| Function | Software launch | Athlete | Artist or maker |
| --- | --- | --- | --- |
| Origin | First rough demo | Empty practice court | Pencil sketch |
| Center action seen twice | Cursor sends a task, then the result appears | Takeoff, then the landing | First pull of ink, then the print lifts |
| Archive | Early screens, notes, test devices | Practice frames, shoes, travel | Swatches, rejects, studio snapshots |
| Mechanism | Browser completes one visible step | Foot plants | Roller turns |
| Reaction | A real tester leans in | Teammates react | First viewer gets closer |
| Exit | Finished work scrolls past | Ball leaves frame | Print slides into a sleeve |

For a Buddy edit, start with a rough browser test and a glimpse of the finished task. Use a real screen recording as the central action. Build the stack from early UI crops. Return to the same task at frame 217 with the result plainly visible. If the user wants a founding-member invitation, add a separate readable hold after the flyby and report the longer runtime. Never put the invitation in a three-frame slot.

For limited media, cut multiple non-overlapping moments from one recording. Pair a wide shot with a detail crop. Reuse the opening motif once with intent. With only a few strong images, trim the number of cards and alternate bursts instead of repeating one identical frame. Preserve the main holds and avoid simulating a real event the user has no evidence for.

## Place the two signature effects

**Photo stack, frames 22–53.** Put the strongest movement near the top center. Start it three frames before the first card. Add one new still at each of these frames, from the bottom layer to the top layer.

| Edge | Frames | Direction |
| --- | --- | --- |
| Left | 25, 27, 30, 31, 33 | A wide picture at the top, two overlapping pairs below |
| Bottom | 34, 36, 39 | Move across the lower third |
| Right | 40, 45, 48, 49 | Climb, fill a gap, cap the stack near the top |

Use opaque rectangles, no borders and no easing. Keep every earlier image visible underneath. Hold the complete stack for five frames. At 54 replace every layer with one full-screen reaction. In a timeline editor, set the out-point of each photo to the same exclusive frame.

**Windows, frames 121–152.** Use one black track and one clip at a time above it. Cut the position, size and content simultaneously. The final centered window gives the eye somewhere to land before the full-frame crowd. These percentages describe a 4:3 canvas.

| In frame | Left | Top | Width | Height |
| --- | ---: | ---: | ---: | ---: |
| 121 | 10% | 9.5% | 41% | 31% |
| 127 | 38% | 12.5% | 58% | 58% |
| 132 | 0% | 25% | 71.6% | 53.7% |
| 138 | 31% | 30% | 54% | 54% |
| 144 | 15% | 15% | 70% | 70% |

## Cut to a new track

Start with an original or authorized track. Favor a bright, clipped pulse with room for a vocal pickup, a busier middle, an instrumental break and a return. Treat these as options for selecting material. The timing map contains no audio or musical notes.

1. Find a strong release in the actual recording. Set the first clear reaction at 1.800 s against that accent. For an accent at source time 2.200 s, skip 0.400 s using `--audio-in 0.4`. For a negative offset, choose a later accent or prepend silence in an audio editor.
2. Listen at 2.500, 6.000 and 9.900 s. Each short run uses 0.100 s spacing. Shift the run together a frame or two if necessary, borrowing from the surrounding holds. Check the returns at 3.100, 6.700 and 10.500 s. Keep shot starts increasing.
3. For a very different tempo, place key accents first. Within a section between anchors A and B, move a cut at F to `newA + round((F - A) * (newB - newA) / (B - A))`. Quantize absolute positions. Keep one frame between separate events. Move card times and the clear frame with the base shot. Listen again.
4. A picture-only preview is fine. For a mixed release, check that the bed actually plays, reaches the last frame and has no abrupt unplanned cutoff. The renderer uses only the supplied external audio, pads a short tail with silence and trims excess. It does no beat detection, level balancing or fade.

## Plan fields

Copy the timeline with `init`. Plain JSON can also be edited or consumed by another tool. All timing is absolute on a 30 fps clock. This is a practical reconstruction of the edit. The geometry is approximate, and exposure changes within shots are left to the new footage.

| Field | Meaning |
| --- | --- |
| `fps`, `end` | Fixed 30 fps. End is exclusive. 380 means frames 0–379. |
| `shots` | Main track. Each shot lasts until the next `at` or the exclusive end. Missing `box` means full bleed. |
| `cards`, `clear` | Overlay track. Cards are stills, including when a video frame is used. They persist until `clear`. Use an empty array to omit them. |
| `id`, `cue` | Unique name, optional selection hint. Preview labels never burn into the real edit. |
| `at`, `box` | Integer in-frame and optional normalized [left, top, width, height]. Cards require a box. |
| `file`, `start` | Local path and source offset in seconds. A still ignores the offset. A movie needs enough playable frames after the offset. |
| `center` | Horizontal and vertical bias for removing excess image area, from 0 to 1. A value of 1 retains the right or bottom edge. |

For example, replace the corresponding entry in a plan with the following shot. It will run until the shot at frame 235.

```json
{"at": 217, "id": "launch", "file": "media/browser demo.mp4", "start": 8.25, "center": [0.7, 0.5]}
```

Use JPEG, PNG, WebP, TIFF or BMP stills and MP4, MOV, WebM, MKV, AVI, M4V or MPEG footage. Keep paths local. The file matcher uses the immediate media folder, without subfolders. Assign arbitrary names manually in JSON. Re-encode unusual orientation, non-square pixels or HDR to upright square-pixel SDR first.

## Export and inspect

- Use `--size 1440x1080` for the 4:3 master, `1080x1920` for portrait or `1920x1080` for widescreen. Video fills each box by cropping. Portrait compresses the stack toward the center and preserves the inset aspect ratios. Check every face and action near the edges, especially when changing format.
- `--seconds 15` rescales the entire timing grid to 450 frames. It changes slot lengths and leaves playback speed alone. Use longer source trims as needed. To add a title hold without stretching the film, append a prepared title still at 380, raise `end` to 440 and omit `--seconds`.
- Inspect 24/25, 49/53/54, 120/121, 152/153, 217 and 379 in the default cut. Check that each boundary is clean, that the main action is visible twice, and that the ending cuts on motion. Check the three short runs again on a phone-sized view. Replace any uncomfortable rapid brightness swings.
- If FFprobe is available, verify the output with the following command. Expect H.264 video at 30 fps and 380 frames by default. Expect an AAC stream only if a bed was supplied.

```sh
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of compact final.mp4
```
