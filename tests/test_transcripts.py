"""Checks for WebVTT-derived plain-text transcripts and static site integrity."""

import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_index  # noqa: E402


class TranscriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.videos = json.loads((ROOT / "videos.json").read_text(encoding="utf-8"))
        cls.html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")

    def test_vtt_parser_strips_metadata_tags_and_groups_paragraphs(self) -> None:
        sample = (
            "\ufeffWEBVTT - Demo\n\n"
            "NOTE comment block\n\n"
            "1\n"
            "00:00.100 --> 00:02.000 line:60% align:center\n"
            "<v Speaker>First <i>line</i>\n"
            "continues here.</v>\n\n"
            "2\n"
            "00:02.500 --> 00:04.000\n"
            "Second sentence.\n\n"
            "3\n"
            "00:06.000 --> 00:08.000\n"
            "New paragraph after pause.\n"
        )
        self.assertEqual(
            build_index.vtt_to_paragraphs(sample),
            ["First line continues here. Second sentence.", "New paragraph after pause."],
        )

    def test_every_video_has_cleaned_txt_transcript_linked_under_player(self) -> None:
        transcripts_dir = ROOT / "site" / "transcripts"
        actual_files = {p.name for p in transcripts_dir.glob("*.txt")}
        expected_files = {f"{v['id']}.txt" for v in self.videos}
        self.assertEqual(actual_files, expected_files)

        for v in self.videos:
            vid = v["id"]
            vtt_path = ROOT / "site" / "captions" / f"{vid}.vtt"
            txt_path = transcripts_dir / f"{vid}.txt"
            self.assertTrue(vtt_path.is_file(), f"Missing caption file {vtt_path}")
            self.assertTrue(txt_path.is_file(), f"Missing transcript file {txt_path}")

            paragraphs = build_index.vtt_to_paragraphs(vtt_path.read_text(encoding="utf-8"))
            self.assertGreater(len(paragraphs), 0)
            expected_txt = build_index.format_transcript_txt(v, paragraphs)
            txt = txt_path.read_text(encoding="utf-8")
            self.assertEqual(txt, expected_txt)
            self.assertNotIn("-->", txt)
            self.assertNotIn("WEBVTT", txt)
            for para in paragraphs:
                self.assertIn(para, txt)

            self.assertIn(f'href="transcripts/{vid}.txt"', self.html)
            self.assertIn(f'src="captions/{vid}.vtt"', self.html)
            article_match = re.search(
                rf'<article id="{re.escape(vid)}".*?</article>', self.html, re.S
            )
            self.assertIsNotNone(article_match)
            article_html = article_match.group(0)
            self.assertIn(f'id="{vid}-title"', article_html)
            self.assertIn(f'aria-labelledby="{vid}-title"', article_html)
            self.assertIn(f'aria-describedby="{vid}-about"', article_html)
            video_match = re.search(r"<video\b[^>]*>(.*?)</video>", article_html, re.S)
            self.assertIsNotNone(video_match)
            video_inner = video_match.group(1)
            self.assertIn(f'aria-labelledby="{vid}-title"', video_match.group(0))
            self.assertRegex(
                video_inner,
                rf'<p hidden>[^<]*<a href="videos/{re.escape(vid)}\.mp4" download>[^<]+</a>\.</p>',
            )
            outside_hidden = re.sub(r"<(?:source|track)\b[^>]*>|<p hidden>.*?</p>", "", video_inner, flags=re.S)
            self.assertEqual(outside_hidden.strip(), "")
            self.assertLess(
                article_html.index("</video>"),
                article_html.index(f'href="transcripts/{vid}.txt"'),
            )
            for para in paragraphs:
                self.assertIn(para, html.unescape(article_html))

    def test_the_site_publishes_videos_json_byte_for_byte(self) -> None:
        # https://autonomics-labs.github.io/arm-planning-videos/videos.json: the course links each chapter's video
        # from this list, so it must be the one in the repo, unchanged.
        self.assertEqual((ROOT / "site" / "videos.json").read_bytes(), (ROOT / "videos.json").read_bytes())

    def test_generated_index_is_up_to_date(self) -> None:
        transcripts: dict[str, tuple[list[str], int]] = {}
        for v in self.videos:
            vid = v["id"]
            paragraphs = build_index.vtt_to_paragraphs(
                (ROOT / "site" / "captions" / f"{vid}.vtt").read_text(encoding="utf-8")
            )
            txt = build_index.format_transcript_txt(v, paragraphs)
            transcripts[vid] = (paragraphs, len(txt.encode("utf-8")))
        self.assertEqual(self.html, build_index.page(self.videos, transcripts))

    def test_no_third_party_subresource_requests(self) -> None:
        self.assertIn("default-src 'none'", self.html)
        self.assertIsNone(re.search(r"<script\b", self.html, re.I))
        self.assertIsNone(re.search(r'\b(?:src|poster)="https?://', self.html, re.I))
        self.assertIsNone(re.search(r'<link\b[^>]*\bhref="https?://', self.html, re.I))


if __name__ == "__main__":
    unittest.main()
