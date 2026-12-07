# Arm Planning Is Not Magic: course videos

Short screen recordings for the [Arm Planning Is Not Magic](https://autonomics-labs.github.io/arm-planning-is-not-magic/)
course ([repository](https://github.com/autonomics-labs/arm-planning-is-not-magic)): one per chapter, each built
around a **predict, then watch** moment.

**Watch them:** <https://autonomics-labs.github.io/arm-planning-videos/>

> **Status: silent drafts, narration coming.** The voice is recorded later. Until then the text on screen (also
> in each video's caption track) tells the story, and the page shows each video's draft narration as text.

## What's here

| Video | Chapter | Shows | Length |
|---|---|---|---|
| `00-start-here` | 00 Start here | `demos/00_start_here.py` in Meshcat, course v1.1.1 (the #86 capsule fix's scene) | 24 s |
| `01-configuration-space` | 01 | the `<cspace-twin>` widget | 26 s |
| `03-ik-vs-planning` | 03 | the `<ur5-viewer>` widget: 8 IK branches for one tool pose | 33 s |
| `04-collision-checking` | 04 | the `<edge-tunnel>` widget: a coarse edge check tunnels through a thin wall | 43 s |
| `05-sampling-based-planning` | 05 | the `<planner-stepper>` widget: RRT and a narrow gap | 19 s |
| `06-path-smoothing` | 06 | the `<path-smoothing>` widget | 29 s |
| `08-toppra` | 08 | the `<toppra-phase-plane>` widget | 36 s |

Every number in the on-screen captions was read from the widget's own `getState()` (or demo 00's own output) while
recording, not typed in. Chapters 02, 07, 09, 10 and the capstone are scripted but not recorded yet.

```
site/index.html        the page (generated: python tools/build_index.py, from videos.json)
site/style.css
site/videos/           NN-name.mp4 (H.264, 1280x720, 30 fps, faststart) and NN-name.webm (VP9), no audio yet
site/posters/          one frame per video, shown until it plays
site/captions/         WebVTT: the on-screen text, at the moment it appears
videos.json            title, chapter link, length, sizes, status and draft narration of each video
```

## Privacy and performance

The page has no scripts, no cookies, no analytics and no third-party requests; its Content-Security-Policy allows
only this site. Videos use `preload="none"`, so nothing but the poster images downloads until a reader presses
play; GitHub Pages then streams them with HTTP range requests. The whole set is under 10 MB.

## Adding the narration (owner)

1. Record the voice for a video against its script (the course team's `scripts/NN-*.md`) and mux it in, e.g.
   `ffmpeg -i site/videos/03-ik-vs-planning.mp4 -i voice.m4a -c:v copy -c:a aac -b:a 96k -movflags +faststart out.mp4`
   (and the same for the WebM, with `-c:a libopus`).
2. Replace `site/captions/NN-*.vtt` with captions of what is said, timed to the voice.
3. In `videos.json`, change that video's `status` and drop "No sound yet" if you like; run
   `python tools/build_index.py` and commit. Pushing to `main` publishes the site (`.github/workflows/pages.yml`).

Keep each file under GitHub Pages' 100 MB limit, and the whole site under 1 GB.

## Licence

- **Videos, posters and captions:** © 2026 Shahwaz Khan, [CC BY 4.0](LICENSE-media.md) (attribution:
  *"Arm Planning Is Not Magic, by Shahwaz Khan (CC BY 4.0)"*).
- **Site code:** MIT, see [LICENSE](LICENSE).
- The UR5 meshes shown are © Universal Robots, BSD-3-Clause.
