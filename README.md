# Arm Planning Is Not Magic: course videos

Short screen recordings for the [Arm Planning Is Not Magic](https://autonomics-labs.github.io/arm-planning-is-not-magic/latest/)
course ([repository](https://github.com/autonomics-labs/arm-planning-is-not-magic)): one per chapter, each built
around a **predict, then watch** moment.

**Watch them:** <https://autonomics-labs.github.io/arm-planning-videos/>

Each video is 720p H.264/MP4 (AAC audio, normalised to -16 LUFS) and VP9/WebM (Opus audio), paired with timed WebVTT
captions and a full transcript.

## What's here

| Video | Chapter | Shows | Length |
|---|---|---|---|
| `00-start-here` | 00 Start here | `demos/00_start_here.py` in viser, course v2.0.0 | 24 s |
| `01-configuration-space` | 01 | the configuration-space twin widget | 25 s |
| `02-forward-kinematics` | 02 | the Jacobian velocity-ellipse widget: what the elbow singularity costs | 32 s |
| `03-ik-vs-planning` | 03 | the UR5 inverse-kinematics viewer: 8 IK branches for one tool pose | 33 s |
| `04-collision-checking` | 04 | the collision-checking widget: a coarse edge check tunnels through a thin wall | 43 s |
| `05-sampling-based-planning` | 05 | the sampling-planner widget: RRT and a narrow gap | 19 s |
| `06-path-smoothing` | 06 | the path-smoothing widget | 29 s |
| `07-path-vs-trajectory` | 07 | the trajectory-scrubber widget: one curve, stop at each waypoint, and uniform scaling | 26 s |
| `08-toppra` | 08 | the TOPP-RA timing widget | 32 s |
| `09-ruckig-vs-toppra` | 09 | the Ruckig-vs-TOPP-RA widget: how much time comes from the stop vs the jerk limit | 32 s |
| `10-controllers-and-execution` | 10 | the tracking-controller widget: feedforward, stiffer feedback, and latency | 38 s |
| `11-constrained-motion` | 11 (optional) | Cup upright on line A; the joint-step guard stops line D, in viser, course v2.0.0 | 39 s |
| `13-informed-rrt-star` | 13 (advanced) | demo 13's cost-against-checks curves: rrt_star as shipped, uniform samples, and Informed RRT* | 42 s |
| `14-optimization-planning` | 14 (advanced) | demo 14's disk on the straight line: CHOMP, TrajOpt-lite and STOMP end on the side the seed picked | 45 s |
| `15-production-speed` | 15 (advanced) | chapter 15's batch-check costs, and how few thin-model paths stay valid | 43 s |
| `capstone-pick-and-place` | Capstone (optional) | Seven-stage pick-and-place; the valid reference still tips the cup, in viser, course v2.0.0 | 42 s |

Chapter 11 and the capstone are optional material. From course v1.5.0 the main path ends at chapter 12, [from this
course to a production robot](https://autonomics-labs.github.io/arm-planning-is-not-magic/latest/12_production_robot/),
which is reading only and has no video.

Every number in the on-screen captions was read from the widget's own `getState()` or the recorded demo’s own
paths and output while recording, not typed in. (Chapters 13-15 are drawn from the course demos' own output, with matplotlib; chapter 15's batch timings are the chapter figure's.)

```
site/index.html        the page (generated: python tools/build_index.py, from videos.json and site/captions/)
site/style.css
site/videos/           NN-name.mp4 (H.264 + AAC, 1280x720, 30 fps, faststart) and NN-name.webm (VP9 + Opus)
site/posters/          one frame per video, shown until it plays
site/captions/         WebVTT: timed captions matching the spoken narration
site/transcripts/      plain-text transcripts cleaned into paragraphs from site/captions/*.vtt
videos.json            title, chapter link, length, sizes, status and transcript of each video
site/videos.json       the same file, published (generated: a byte copy, by tools/build_index.py)
```

The list is published at <https://autonomics-labs.github.io/arm-planning-videos/videos.json>. The course reads it
to link each chapter to its video, so `videos.json` is the one list of which chapters have one.

## Privacy and performance

The page has no scripts, no cookies, no analytics and no third-party requests; its Content-Security-Policy allows
only this site. Videos use `preload="none"`, so nothing but the poster images downloads until a reader presses
play; GitHub Pages then streams them with HTTP range requests. The whole site is under 28 MB.

## Re-rendering or replacing narration

1. Render audio against the time-aligned cue specs (or record a replacement track) and mux into both MP4 (`-c:a aac -b:a 96k -movflags +faststart`) and WebM (`-c:a libopus -b:a 64k`), normalised to `-16 LUFS` without clipping.
2. Replace `site/captions/NN-*.vtt` with captions timed to the spoken narration. For recordings with a side panel, keep `line:60% position:81%,center size:33% align:center` on each cue: this places captions in the empty lower-right panel, clear of the widget controls and metrics. Demo 00 uses the default caption position.
3. Update `videos.json` (`mp4_kb`, `webm_kb`, `narration`) and run `python3 tools/build_index.py` before committing. Pushing to `main` publishes the site (`.github/workflows/pages.yml`).

Keep each file under GitHub Pages' 100 MB limit, and the whole site under 1 GB.

## Licence and credits

- **Videos, posters and captions:** © 2026 Shahwaz Khan, [CC BY 4.0](LICENSE-media.md) (attribution:
  *"Arm Planning Is Not Magic, by Shahwaz Khan (CC BY 4.0)"*).
- **Narration:** synthetic voice (ElevenLabs, stock voice Bill, Eleven v4 model).
- **Site code:** MIT, see [LICENSE](LICENSE).
- The UR5 meshes shown are © Universal Robots, BSD-3-Clause.
