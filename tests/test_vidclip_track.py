import json
import tempfile
import unittest
from pathlib import Path

import vidclip_track as track


class TrackSeedTests(unittest.TestCase):
    def test_seed_matches_dec5_baseline(self):
        state = track.seed_state()
        snap = track.latest_snapshot(state)
        self.assertEqual(snap["date"], "2026-12-05")
        self.assertEqual(snap["followers"], 204)
        self.assertEqual(snap["total_likes"], 4397)
        self.assertEqual(snap["videos"]["Chrys Part 1"]["views"], 26)
        self.assertEqual(snap["videos"]["Chrys Part 2"]["views"], 32)
        self.assertEqual(snap["videos"]["Chrys Part 3"]["views"], 29)
        self.assertEqual(snap["videos"]["Sauce Walka Part 3"]["views"], 50)
        self.assertEqual(snap["videos"]["Tommy G drone"]["views"], 1114)
        self.assertEqual(snap["videos"]["Tommy G drone"]["likes"], 16)
        self.assertEqual(track.posted_clip_count(state), 7)

    def test_seed_points_and_level(self):
        state = track.seed_state()
        # 7 posted clips x 10 = 70; total views 1370 // 10 = 137; no follower gain.
        self.assertEqual(track.total_views(track.latest_snapshot(state)), 1370)
        self.assertEqual(track.compute_points(state), 207)
        self.assertEqual(track.level_for_points(207), 2)

    def test_points_count_follower_gain(self):
        state = track.seed_state()
        state["snapshots"].append({**track.seed_snapshot(), "date": "2026-12-06", "followers": 214})
        # 207 + 10 followers x 5 = 257.
        self.assertEqual(track.compute_points(state), 257)

    def test_level_thresholds(self):
        self.assertEqual(track.level_for_points(0), 1)
        self.assertEqual(track.level_for_points(99), 1)
        self.assertEqual(track.level_for_points(100), 2)
        self.assertEqual(track.level_for_points(250), 3)
        self.assertEqual(track.level_for_points(500), 4)
        self.assertEqual(track.level_for_points(1000), 5)
        self.assertEqual(track.level_for_points(2000), 6)

    def test_badges_from_seed(self):
        # Tommy G at 1114 views earns both view badges; followers still 204.
        earned = track.earned_badges(track.seed_state())
        self.assertIn("First 100 views on a clip", earned)
        self.assertIn("Breakout 500 views", earned)
        self.assertNotIn("250 followers", earned)
        self.assertNotIn("500 followers", earned)
        self.assertNotIn("7-day posting streak", earned)

    def test_next_badge_after_seed(self):
        nxt = track.next_badge(track.seed_state())
        self.assertEqual(nxt["name"], "250 followers")
        self.assertIn("204/250", nxt["progress"])

    def test_streak_consecutive_days(self):
        state = track.seed_state()
        self.assertEqual(track.posting_streak(state), 1)
        state["posts"] = [
            {"title": "A", "date": "2026-12-01"},
            {"title": "B", "date": "2026-12-02"},
            {"title": "C", "date": "2026-12-03"},
            {"title": "D", "date": "2026-12-05"},
        ]
        self.assertEqual(track.posting_streak(state), 3)

    def test_seven_day_streak_earns_badge(self):
        state = track.seed_state()
        state["posts"] = [{"title": "Day {}".format(i), "date": "2026-12-0{}".format(i)}
                          for i in range(1, 8)]
        self.assertEqual(track.posting_streak(state), 7)
        self.assertIn("7-day posting streak", track.earned_badges(state))

    def test_snapshot_diff(self):
        old = track.seed_snapshot()
        new = {**track.seed_snapshot(), "date": "2026-12-06", "followers": 210,
               "total_likes": 4400}
        new["videos"] = {k: dict(v) for k, v in old["videos"].items()}
        new["videos"]["Chrys Part 1"]["views"] = 40
        new["videos"]["Chrys Part 4"] = {"views": 12, "likes": 1, "comments": 0}
        diff = track.snapshot_diff(old, new)
        self.assertEqual(diff["followers_change"], 6)
        self.assertEqual(diff["total_likes_change"], 3)
        self.assertEqual(diff["videos"]["Chrys Part 1"]["views_change"], 14)
        self.assertIn("Chrys Part 4", diff["new_videos"])

    def test_add_snapshot_requires_date(self):
        state = track.seed_state()
        with self.assertRaises(ValueError):
            track.add_snapshot(state, {"followers": 205})

    def test_state_save_load_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "track.json"
            track.save_state(track.seed_state(), path)
            loaded = track.load_state(path)
            self.assertEqual(loaded["account"], "@exittheloop")
            self.assertEqual(loaded["snapshots"][0]["followers"], 204)

    def test_report_format(self):
        report = track.build_report(track.seed_state())
        text = track.format_report(report)
        self.assertIn("Level: 2", text)
        self.assertIn("Points: 207", text)
        self.assertIn("Breakout 500 views", text)
        self.assertIn("Next badge: 250 followers", text)


if __name__ == "__main__":
    unittest.main()
