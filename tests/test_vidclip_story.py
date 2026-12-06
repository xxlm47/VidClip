import tempfile
import unittest
from pathlib import Path
import vidclip_story

class TranscriptAnalysisTests(unittest.TestCase):
    def test_parse_srt_and_score_hook_payoff(self):
        content = "1\n00:00:01,000 --> 00:00:03,000\nWhat happened here?\n\n2\n00:00:03,000 --> 00:00:05,000\nBut then they found out!\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.srt"
            path.write_text(content, encoding="utf-8")
            cues = vidclip_story.parse_subtitles(str(path))
        self.assertEqual(len(cues), 2)
        result = vidclip_story.score_transcript_window(0, 8, cues)
        self.assertGreater(result["score"], 0)
        self.assertEqual(result["signals"]["question_marks"], 1)
        # Only "found out" is a payoff phrase. "But then" moved from
        # PAYOFF_TERMS to TURN_TERMS in 5166b06, so it counts as a
        # story turn now, not a second payoff hit.
        self.assertEqual(result["signals"]["payoff_phrase_hits"], 1)
        self.assertEqual(result["signals"]["story_turn_phrase_hits"], 1)

    def test_invalid_sidecar_fails_clearly(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.srt"
            path.write_text("no timestamps", encoding="utf-8")
            with self.assertRaises(ValueError):
                vidclip_story.parse_subtitles(str(path))

    def test_webvtt_markup(self):
        content = "WEBVTT\n\n00:00:01.000 --> 00:00:02.500\n<c>Look at this</c>\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.vtt"
            path.write_text(content, encoding="utf-8")
            cues = vidclip_story.parse_subtitles(str(path))
        self.assertEqual(cues[0].text, "Look at this")
        self.assertAlmostEqual(cues[0].end, 2.5)


    def test_story_evidence_includes_arc_and_uncertainty(self):
        cues = [
            vidclip_story.Cue(0, 4, "What happened here? Watch what happens next."),
            vidclip_story.Cue(5, 25, "The officers explain the situation and show the evidence."),
            vidclip_story.Cue(26, 50, "But then the witness revealed what really happened."),
            vidclip_story.Cue(51, 80, "In the end, the court reached a decision."),
        ]
        result = vidclip_story.score_transcript_window(0, 80, cues)
        self.assertGreaterEqual(result["signals"]["story_arc_signals"], 2)
        self.assertTrue(result["evidence"])
        self.assertIn("uncertainty", result)
        self.assertIn("evidence_text", result)

    def test_near_duplicate_story_detection(self):
        first = "The officers found evidence inside the vehicle and explained the arrest."
        second = "The officers found evidence inside the vehicle and explained the arrest again."
        unrelated = "A cooking recipe explains how to prepare vegetables for dinner."
        self.assertTrue(vidclip_story.is_near_duplicate(first, second))
        self.assertFalse(vidclip_story.is_near_duplicate(first, unrelated))

    def test_evidence_intervals_are_clipped_to_final_window(self):
        cues = [
            vidclip_story.Cue(478.0, 482.0, "Payoff happened before the clip."),
            vidclip_story.Cue(500.0, 504.0, "The in-window evidence."),
            vidclip_story.Cue(584.0, 590.0, "The cue continues after the clip."),
        ]
        result = vidclip_story.score_transcript_window(495.0, 585.0, cues)
        self.assertEqual(len(result["evidence_cues"]), 2)
        self.assertEqual(result["evidence_cues"][0]["start"], 500.0)
        self.assertEqual(result["evidence_cues"][1]["end"], 585.0)
        self.assertNotIn("source_start", result["evidence_cues"][0])
        for evidence in result["evidence_cues"]:
            self.assertGreaterEqual(evidence["start"], 495.0)
            self.assertLessEqual(evidence["end"], 585.0)

    def test_final_window_validation_drops_outside_evidence(self):
        from types import SimpleNamespace
        candidate = SimpleNamespace(start=495.0, end=585.0, story_score=0.0,
                                     story_analysis=None, reasons=[])
        cues = [
            vidclip_story.Cue(478.0, 482.0, "Outside payoff."),
            vidclip_story.Cue(510.0, 515.0, "Inside setup."),
        ]
        result = vidclip_story.validate_candidate_evidence(candidate, cues)
        self.assertEqual(candidate.story_score, result["score"])
        self.assertEqual([e["text"] for e in result["evidence_cues"]], ["Inside setup."])

if __name__ == "__main__":
    unittest.main()
