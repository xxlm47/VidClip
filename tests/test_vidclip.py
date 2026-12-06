import importlib
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

import vidclip


def _reload_vidclip_blocking(blocked_name):
    """Re-import vidclip with one optional module made unimportable.

    Setting ``sys.modules[name] = None`` makes ``from <name> import ...``
    raise ImportError, which is exactly what a missing file does — no
    stub module is involved. Returns the freshly imported vidclip module.
    """
    sys.modules[blocked_name] = None
    sys.modules.pop("vidclip", None)
    return importlib.import_module("vidclip")


def _restore_vidclip():
    """Restore the real vidclip module after a blocking reload."""
    for name in ("vidclip", "vidclip_story", "vidclip_subtitles"):
        sys.modules.pop(name, None)
    return importlib.import_module("vidclip")


class VidClipBaselineTests(unittest.TestCase):
    def test_defaults_are_six_clips_90_to_120_seconds_without_subtitles(self):
        args = vidclip.build_parser().parse_args(["analyze", "input.mp4"])
        self.assertEqual(args.clips, 6)
        self.assertEqual(args.min_duration, 90.0)
        self.assertEqual(args.min_importance, 35.0)
        self.assertEqual(args.max_duration, 120.0)
        self.assertEqual(args.subtitle_mode, "none")

    def test_candidates_respect_90_second_default_minimum(self):
        candidates = vidclip.make_candidates([(0.0, 600.0)], 600.0, 90.0, 120.0)
        self.assertTrue(candidates)
        self.assertTrue(all(90.0 <= item.duration <= 120.0 for item in candidates))

    def test_export_validation_rejects_45_second_clip_when_90_required(self):
        fake = subprocess.CompletedProcess(
            args=["ffprobe"], returncode=0, stdout=json.dumps({
                "format": {"duration": "45.0"},
                "streams": [{"codec_type": "video", "width": 1080, "height": 1920}]
            }), stderr=""
        )
        with patch.object(vidclip, "run", return_value=fake):
            with self.assertRaisesRegex(RuntimeError, "shorter than the required 90.0s minimum"):
                vidclip.validate_export("clip.mp4", 120.0, False, minimum_duration=90.0)


    def test_hard_minimum_rejects_59_seconds(self):
        args = vidclip.build_parser().parse_args([
            "analyze", "input.mp4", "--min-duration", "59"
        ])
        with patch.object(vidclip.Path, "is_file", return_value=True), \
             patch.object(vidclip, "require_tools"), \
             patch.object(vidclip, "probe", return_value={
                 "duration": 180.0, "has_audio": False, "streams": []
             }):
            with self.assertRaisesRegex(RuntimeError, "at least 60 seconds"):
                vidclip.analyze(args)

    def test_clip_count_cannot_exceed_six(self):
        with patch("sys.argv", [
            "vidclip", "analyze", "input.mp4", "--clips", "7"
        ]):
            with self.assertRaises(SystemExit):
                vidclip.main()

    def test_adaptive_selection_can_return_fewer_than_six(self):
        candidates = [
            vidclip.Candidate(0, 90, 80, .89, 90, []),
            vidclip.Candidate(120, 210, 5, .05, 8, []),
            vidclip.Candidate(240, 330, 70, .78, 72, []),
        ]
        selected = vidclip.choose_non_overlapping(candidates, 6, 400)
        qualified = [item for item in selected if item.score >= 35]
        self.assertEqual(len(qualified), 2)

    def test_scene_evidence_is_recorded_without_changing_audio_score(self):
        candidate = vidclip.Candidate(0, 90, 60, .67, 75, [])
        vidclip.attach_scene_evidence([candidate], [10.0, 25.0, 91.0])
        self.assertEqual(candidate.scene_changes, 2)
        self.assertEqual(candidate.score, 75)

    def test_scene_change_parser_reads_decimal_timestamps(self):
        fake = subprocess.CompletedProcess(
            args=["ffmpeg"], returncode=0, stdout="",
            stderr="pts_time:1.25\npts_time:12.5\n"
        )
        with patch.object(vidclip, "run", return_value=fake):
            self.assertEqual(
                vidclip.detect_scene_changes(vidclip.Path("video.mp4"), 20.0),
                [1.25, 12.5]
            )

    def test_active_regions_are_complement_of_silence(self):
        regions = vidclip.active_regions([(2.0, 3.0), (5.0, 6.0)], 8.0)
        self.assertEqual(regions, [(0.0, 2.0), (3.0, 5.0), (6.0, 8.0)])

    def test_candidate_duration_never_exceeds_limit(self):
        regions = [(0.0, 40.0), (45.0, 95.0)]
        candidates = vidclip.make_candidates(regions, 100.0, 15.0, 60.0)
        self.assertTrue(candidates)
        self.assertTrue(all(c.duration <= 60.001 for c in candidates))

    def test_selection_avoids_duplicate_overlapping_moments(self):
        candidates = [
            vidclip.Candidate(0, 30, 28, .93, 90, []),
            vidclip.Candidate(2, 32, 28, .93, 89, []),
            vidclip.Candidate(60, 90, 28, .93, 88, []),
        ]
        selected = vidclip.choose_non_overlapping(candidates, 2, 100.0)
        self.assertEqual(len(selected), 2)
        self.assertEqual(selected[0].start, 0)
        self.assertEqual(selected[1].start, 60)

    def test_candidate_scan_covers_later_parts_of_long_video(self):
        candidates = vidclip.make_candidates([(0.0, 300.0)], 300.0, 15.0, 120.0)
        self.assertTrue(any(candidate.start > 150.0 for candidate in candidates))

    def test_overlap_seconds_counts_only_active_audio(self):
        self.assertEqual(vidclip.overlap_seconds(0, 30, [(0, 10), (20, 30)]), 20)

    def test_candidate_score_rewards_active_coverage(self):
        quiet = vidclip.make_candidates([(0, 10), (20, 30)], 30, 15, 30)
        active = vidclip.make_candidates([(0, 30)], 30, 15, 30)
        self.assertTrue(quiet and active)
        self.assertGreater(max(c.score for c in active),
                           max(c.score for c in quiet))

    def test_clip_filename_keeps_mp4_extension(self):
        name = vidclip.make_clip_filename(2, 123.4)
        self.assertEqual(name, "clip_02_123_4s.mp4")
        self.assertTrue(name.endswith(".mp4"))

    def test_story_evidence_can_change_candidate_ranking(self):
        technical_winner = vidclip.Candidate(0, 30, 25, .83, 80, [])
        story_winner = vidclip.Candidate(60, 90, 20, .67, 80, [])
        story_winner.story_score = 100
        story_winner.story_analysis = {"cue_count": 3, "evidence_text": "A distinct story arc."}
        selected = vidclip.choose_non_overlapping(
            [technical_winner, story_winner], 1, 100.0)
        self.assertEqual(selected[0].start, 60)

    def test_quiet_windows_remain_available_for_transcript_scoring(self):
        candidates = vidclip.make_candidates([], 240.0, 90.0, 120.0, allow_silent=True)
        self.assertTrue(candidates)
        self.assertTrue(all(candidate.score == 0.0 for candidate in candidates))
        self.assertTrue(any("no active audio" in reason
                            for candidate in candidates for reason in candidate.reasons))

    def test_silence_only_input_has_no_active_regions(self):
        self.assertEqual(vidclip.active_regions([(0.0, 20.0)], 20.0), [])

    def test_silent_video_candidates_are_unscored_not_discarded(self):
        candidates = vidclip.make_candidates(
            [], 90.0, 15.0, 60.0, allow_silent=True, audio_available=False)
        self.assertTrue(candidates)
        self.assertTrue(all(candidate.score == 0.0 for candidate in candidates))
        self.assertTrue(all(candidate.active_ratio == 0.0 for candidate in candidates))
        self.assertTrue(all(any("no audio stream" in reason for reason in candidate.reasons)
                            for candidate in candidates))


class OptionalImportIsolationTests(unittest.TestCase):
    """A missing optional module must not disable an unrelated one.

    Regression test for the review finding: vidclip.py used to import the
    story module and the subtitle module inside a single try block, so a
    missing vidclip_subtitles.py set every story helper to None and a
    transcript failed with "Transcript helper is unavailable" even though
    vidclip_story.py was present. The imports are now in two independent
    blocks, each nulling only the names it owns.
    """

    def test_story_analysis_survives_missing_subtitle_module(self):
        blocked = _reload_vidclip_blocking("vidclip_subtitles")
        try:
            self.assertIsNotNone(blocked.attach_transcript_scores)
            self.assertIsNotNone(blocked.parse_subtitles)
            self.assertIsNotNone(blocked.is_near_duplicate)
            self.assertIsNotNone(blocked.validate_candidate_evidence)
            self.assertIsNone(blocked.transcribe_with_whisper)
            self.assertIsNone(blocked.write_clip_srt)
            self.assertIsNone(blocked.burn_subtitles_filter)
            self.assertIsNone(blocked.extract_embedded_subtitles)
            # Transcript scoring still works with the real story module.
            from vidclip_story import Cue
            candidate = blocked.Candidate(0.0, 90.0, 80.0, 0.89, 80.0, [])
            cues = [Cue(0.0, 30.0, "Meet John. He lived in Texas."),
                    Cue(30.0, 60.0, "After that, things got worse."),
                    Cue(60.0, 90.0, "But then they found out the truth.")]
            blocked.attach_transcript_scores([candidate], cues)
            self.assertGreater(candidate.story_score, 0)
        finally:
            _restore_vidclip()

    def test_subtitle_helpers_survive_missing_story_module(self):
        blocked = _reload_vidclip_blocking("vidclip_story")
        try:
            self.assertIsNone(blocked.attach_transcript_scores)
            self.assertIsNone(blocked.parse_subtitles)
            self.assertIsNone(blocked.is_near_duplicate)
            self.assertIsNone(blocked.validate_candidate_evidence)
            self.assertIsNotNone(blocked.transcribe_with_whisper)
            self.assertIsNotNone(blocked.write_clip_srt)
            self.assertIsNotNone(blocked.burn_subtitles_filter)
            self.assertIsNotNone(blocked.extract_embedded_subtitles)
        finally:
            _restore_vidclip()

    def test_export_clip_fails_clearly_without_burn_helper(self):
        candidate = vidclip.Candidate(0.0, 90.0, 80.0, 0.89, 80.0, [])
        with patch.object(vidclip, "burn_subtitles_filter", None):
            with self.assertRaisesRegex(RuntimeError, "Subtitle helper unavailable"):
                vidclip.export_clip("input.mp4", candidate, "clip.mp4",
                                    "source", 1, subtitle_path="clip.srt")

    def test_export_clip_without_subtitles_does_not_need_burn_helper(self):
        candidate = vidclip.Candidate(0.0, 90.0, 80.0, 0.89, 80.0, [])
        fake = subprocess.CompletedProcess(args=["ffmpeg"], returncode=0,
                                           stdout="", stderr="")
        with patch.object(vidclip, "burn_subtitles_filter", None), \
                patch.object(vidclip, "run", return_value=fake):
            vidclip.export_clip("input.mp4", candidate, "clip.mp4", "source", 1)


if __name__ == "__main__":
    unittest.main()
