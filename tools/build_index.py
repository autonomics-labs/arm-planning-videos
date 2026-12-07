"""Write site/index.html from videos.json. Standard library only; run it after changing videos.json:

    python tools/build_index.py

The page has no scripts, no cookies and nothing from other servers (its Content-Security-Policy says so). Videos
load only when played (preload="none"); the poster frame shows until then.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURSE = "https://autonomics-labs.github.io/arm-planning-is-not-magic/"
REPO = "https://github.com/autonomics-labs/arm-planning-videos"


def article(v: dict) -> str:
    vid, n = escape(v["id"]), escape(v["chapter"])
    course_link_text = escape(v.get("course_link_text", f"Read chapter {v['chapter']} on the course site"))
    optional_label = "Optional material. " if v.get("optional") else ""
    narration = "\n".join(f"          <p>{escape(line)}</p>" for line in v["narration"])
    return f"""
    <article id="{vid}" aria-labelledby="{vid}-title">
      <h2 id="{vid}-title"><span class="num">{n}</span> {escape(v["title"])}</h2>
      <video controls preload="none" playsinline width="1280" height="720" poster="posters/{vid}.jpg"
             aria-describedby="{vid}-about">
        <source src="videos/{vid}.mp4" type="video/mp4">
        <source src="videos/{vid}.webm" type="video/webm">
        <track kind="captions" srclang="en" label="English" src="captions/{vid}.vtt">
        Your browser can't play this video here: <a href="videos/{vid}.mp4">download the MP4</a>.
      </video>
      <p id="{vid}-about" class="about">{optional_label}{escape(v["shows"])}. {v["duration_s"]:.0f} s.
        Narration: synthetic voice (Kokoro-82M, Apache 2.0).
        <a href="{escape(v["course_page"])}">{course_link_text}</a> ·
        <a href="videos/{vid}.mp4" download>MP4, {v["mp4_kb"]} kB</a> ·
        <a href="videos/{vid}.webm" download>WebM, {v["webm_kb"]} kB</a></p>
      <details>
        <summary>Transcript</summary>
        <div class="narration">
{narration}
        </div>
      </details>
    </article>"""


def page(videos: list) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy"
        content="default-src 'none'; style-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'">
  <meta name="referrer" content="no-referrer">
  <title>Videos · Arm Planning Is Not Magic</title>
  <meta name="description" content="Narrated screen recordings of demos and interactive widgets for the Arm Planning Is Not Magic course.">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <a class="skip" href="#videos">Skip to the videos</a>
  <header>
    <p class="kicker"><a href="{COURSE}">Arm Planning Is Not Magic</a></p>
    <h1>Course videos</h1>
    <p>Short narrated screen recordings of the course's demos and interactive widgets. Each one asks you to
      <strong>predict</strong> what will happen before it shows you, with timed captions.</p>
    <p>Available now: chapters 00–06, 08, and 10, plus optional chapter 11. Chapters 07 and 09, plus
      the optional capstone, have no video yet.</p>
  </header>
  <main id="videos">{"".join(article(v) for v in videos)}
  </main>
  <footer>
    <p>No cookies, no analytics, no third-party requests: videos load from this site only when you press play.</p>
    <p>Videos, posters and captions: © 2026 Shahwaz Khan, <a href="{REPO}/blob/main/LICENSE-media.md">CC BY 4.0</a>
      (credit: &ldquo;Arm Planning Is Not Magic, by Shahwaz Khan&rdquo;).
      Narration: synthetic voice (<a href="https://huggingface.co/hexgrad/Kokoro-82M">Kokoro-82M</a>, Apache 2.0).
      Site code: <a href="{REPO}/blob/main/LICENSE">MIT</a>. <a href="{REPO}">Source</a> ·
      <a href="{COURSE}">The course</a></p>
  </footer>
</body>
</html>
"""


def main() -> None:
    videos = json.loads((ROOT / "videos.json").read_text(encoding="utf-8"))
    (ROOT / "site" / "index.html").write_text(page(videos), encoding="utf-8")
    print(f"Wrote site/index.html ({len(videos)} videos)")


if __name__ == "__main__":
    main()
