"""Write site/index.html and site/transcripts/*.txt from videos.json and site/captions/*.vtt, and publish
videos.json itself as site/videos.json.

Standard library only; run it after changing videos.json or WebVTT captions:

    python tools/build_index.py

The page has no scripts, no cookies and nothing from other servers (its Content-Security-Policy says so). Videos
load only when played (preload="none"); the poster frame shows until then.
"""
import html
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURSE = "https://autonomics-labs.github.io/arm-planning-is-not-magic/latest/"
REPO = "https://github.com/autonomics-labs/arm-planning-videos"
PARAGRAPH_GAP_SECONDS = 1.4

_CUE_TIMING = re.compile(r"^(\S+)\s+-->\s+(\S+)")
_VTT_TAG = re.compile(r"<[^>]+>")


def _parse_vtt_timestamp(raw: str) -> float:
    """Convert a WebVTT timestamp (MM:SS.mmm or HH:MM:SS.mmm) to seconds."""
    parts = raw.split(":")
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    raise ValueError(f"Unsupported WebVTT timestamp: {raw!r}")


def vtt_to_paragraphs(vtt_text: str, gap_threshold: float = PARAGRAPH_GAP_SECONDS) -> list[str]:
    """Parse WebVTT caption cues and group them into cleaned readable paragraphs."""
    normalized = vtt_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n{2,}", normalized.strip())
    paragraphs: list[str] = []
    current: list[str] = []
    prev_end: float | None = None

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines or lines[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        timing_idx = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_idx is None:
            continue
        match = _CUE_TIMING.match(lines[timing_idx])
        if match is None:
            continue
        start = _parse_vtt_timestamp(match.group(1))
        end = _parse_vtt_timestamp(match.group(2))
        cue = " ".join(lines[timing_idx + 1 :])
        cue = html.unescape(_VTT_TAG.sub("", cue))
        cue = " ".join(cue.split())
        if not cue:
            continue
        if prev_end is not None and (start - prev_end) >= gap_threshold and current:
            paragraphs.append(" ".join(current))
            current = []
        if not current or current[-1] != cue:
            current.append(cue)
        prev_end = end

    if current:
        paragraphs.append(" ".join(current))
    return paragraphs


def format_transcript_txt(v: dict, paragraphs: list[str]) -> str:
    """Format a standalone UTF-8 plain-text transcript for one video."""
    optional_label = "Optional material. " if v.get("optional") else ""
    header = [
        f"{v['chapter']} — {v['title']}",
        f"{optional_label}{v['shows']} ({v['duration_s']:.0f} s).",
        f"Course page: {v['course_page']}",
        "Narration: synthetic voice (Kokoro-82M, Apache 2.0). Licence: CC BY 4.0 (Arm Planning Is Not Magic, by Shahwaz Khan).",
    ]
    return "\n".join(header) + "\n\n" + "\n\n".join(paragraphs) + "\n"


def article(v: dict, paragraphs: list[str], txt_bytes: int) -> str:
    vid, n = escape(v["id"]), escape(v["chapter"])
    course_link_text = escape(v.get("course_link_text", f"Read chapter {v['chapter']} on the course site"))
    optional_label = "Optional material. " if v.get("optional") else ""
    narration = "\n".join(f"          <p>{escape(para)}</p>" for para in paragraphs)
    return f"""
    <article id="{vid}" aria-labelledby="{vid}-title">
      <h2 id="{vid}-title"><span class="num">{n}</span> {escape(v["title"])}</h2>
      <video controls preload="none" playsinline width="1280" height="720" poster="posters/{vid}.jpg"
             aria-labelledby="{vid}-title" aria-describedby="{vid}-about">
        <source src="videos/{vid}.mp4" type="video/mp4">
        <source src="videos/{vid}.webm" type="video/webm">
        <track kind="captions" srclang="en" label="English" src="captions/{vid}.vtt">
        <p hidden>Your browser cannot play embedded video here: <a href="videos/{vid}.mp4" download>download the MP4</a>.</p>
      </video>
      <p id="{vid}-about" class="about">{optional_label}{escape(v["shows"])}. {v["duration_s"]:.0f} s.
        Narration: synthetic voice (Kokoro-82M, Apache 2.0).
        <a href="{escape(v["course_page"])}">{course_link_text}</a> ·
        <a href="transcripts/{vid}.txt">Plain-text transcript, {txt_bytes} B</a> ·
        <a href="videos/{vid}.mp4" download>MP4, {v["mp4_kb"]} kB</a> ·
        <a href="videos/{vid}.webm" download>WebM, {v["webm_kb"]} kB</a></p>
      <details>
        <summary>Transcript</summary>
        <div class="narration">
{narration}
        </div>
      </details>
    </article>"""


def page(videos: list, transcripts: dict[str, tuple[list[str], int]]) -> str:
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
      <strong>predict</strong> what will happen before it shows you, with timed captions and plain-text transcripts.</p>
    <p>Available now: chapters 00–10, plus optional chapter 11 and the optional capstone. The course's last chapter,
      <a href="{COURSE}12_production_robot/">12, from this course to a production robot</a>, has no video: read it on the
      course site.</p>
  </header>
  <main id="videos">{"".join(article(v, *transcripts[v["id"]]) for v in videos)}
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
    transcripts_dir = ROOT / "site" / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    expected_files = {f"{v['id']}.txt" for v in videos}
    for stale in transcripts_dir.glob("*.txt"):
        if stale.name not in expected_files:
            stale.unlink()

    transcripts: dict[str, tuple[list[str], int]] = {}
    for v in videos:
        vid = v["id"]
        vtt_path = ROOT / "site" / "captions" / f"{vid}.vtt"
        paragraphs = vtt_to_paragraphs(vtt_path.read_text(encoding="utf-8"))
        txt = format_transcript_txt(v, paragraphs)
        txt_path = transcripts_dir / f"{vid}.txt"
        txt_path.write_text(txt, encoding="utf-8")
        transcripts[vid] = (paragraphs, len(txt.encode("utf-8")))

    (ROOT / "site" / "index.html").write_text(page(videos, transcripts), encoding="utf-8")
    # The list itself, byte for byte, at a stable URL (.../arm-planning-videos/videos.json): the course reads it to
    # link each chapter's video, so the two sites share one list.
    (ROOT / "site" / "videos.json").write_bytes((ROOT / "videos.json").read_bytes())
    print(f"Wrote site/index.html, site/videos.json and {len(videos)} transcripts")


if __name__ == "__main__":
    main()
