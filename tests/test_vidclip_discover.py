import csv
import json
import tempfile
import unittest
from pathlib import Path

import vidclip_discover as discover


def _candidate(title="Test Clip", **scores):
    base = {"hook_first_10s": 4, "clear_story_60_90s": 4, "visual_variety": 4,
            "stakes_emotion": 4, "searchable_name_place": 4}
    base.update(scores)
    return {"title": title, "source": "Test channel", "scores": base}


class DiscoverScoringTests(unittest.TestCase):
    def test_total_and_recommendation_at_threshold(self):
        result = discover.score_candidate(_candidate())
        self.assertEqual(result["total"], 20)
        self.assertTrue(result["recommend_cut"])
        self.assertEqual(result["verdict"], "CUT")

    def test_below_threshold_is_skip(self):
        result = discover.score_candidate(_candidate(
            hook_first_10s=3, clear_story_60_90s=3, visual_variety=3,
            stakes_emotion=3, searchable_name_place=3))
        self.assertEqual(result["total"], 15)
        self.assertFalse(result["recommend_cut"])
        self.assertEqual(result["verdict"], "SKIP")

    def test_exactly_18_recommends(self):
        result = discover.score_candidate(_candidate(
            hook_first_10s=4, clear_story_60_90s=4, visual_variety=3,
            stakes_emotion=4, searchable_name_place=3))
        self.assertEqual(result["total"], 18)
        self.assertTrue(result["recommend_cut"])

    def test_score_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            discover.score_candidate(_candidate(hook_first_10s=6))
        with self.assertRaises(ValueError):
            discover.score_candidate(_candidate(stakes_emotion=0))

    def test_missing_score_rejected(self):
        bad = {"title": "No scores", "scores": {"hook_first_10s": 5}}
        with self.assertRaises(ValueError):
            discover.score_candidate(bad)

    def test_ranking_orders_by_total_then_title(self):
        ranked = discover.rank_candidates([
            _candidate("Low", hook_first_10s=2, clear_story_60_90s=2, visual_variety=2,
                       stakes_emotion=2, searchable_name_place=2),
            _candidate("High", hook_first_10s=5, clear_story_60_90s=5, visual_variety=5,
                       stakes_emotion=5, searchable_name_place=5),
            _candidate("Mid", hook_first_10s=4, clear_story_60_90s=4, visual_variety=4,
                       stakes_emotion=4, searchable_name_place=4),
        ])
        self.assertEqual([c["title"] for c in ranked], ["High", "Mid", "Low"])
        self.assertEqual([c["rank"] for c in ranked], [1, 2, 3])

    def test_already_posted_flagged_and_not_recommended(self):
        ranked = discover.rank_candidates(
            [_candidate("Chrys Part 4 - Aftermath")],
            posted_titles={"chrys part 4 - aftermath"})
        self.assertTrue(ranked[0]["already_posted"])
        self.assertFalse(ranked[0]["recommend_cut"])
        self.assertEqual(ranked[0]["verdict"], "ALREADY POSTED")

    def test_load_json_and_csv_candidates(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            json_path = folder / "c.json"
            json_path.write_text(json.dumps([_candidate("JSON Clip")]), encoding="utf-8")
            self.assertEqual(discover.load_candidates(json_path)[0]["title"], "JSON Clip")
            csv_path = folder / "c.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "title", "source", "hook", "story", "visual", "stakes", "searchable"])
                writer.writeheader()
                writer.writerow({"title": "CSV Clip", "source": "X", "hook": 5, "story": 5,
                                 "visual": 5, "stakes": 5, "searchable": 5})
            loaded = discover.load_candidates(csv_path)
            self.assertEqual(discover.score_candidate(loaded[0])["total"], 25)

    def test_seed_candidates_rank_and_recommend(self):
        ranked = discover.rank_candidates(discover.SEED_CANDIDATES)
        self.assertEqual(len(ranked), 6)
        self.assertEqual(ranked[0]["title"], "Chrys Part 5 - Evidence")
        self.assertEqual(ranked[0]["total"], 23)
        self.assertTrue(all(c["recommend_cut"] for c in ranked[:3]))
        # Sauce Walka Part 5 (17) is below the 18 cut threshold.
        seed_by_title = {c["title"]: c for c in ranked}
        self.assertEqual(seed_by_title["Sauce Walka Part 5 - OnlyFans interview"]["total"], 17)
        self.assertFalse(seed_by_title["Sauce Walka Part 5 - OnlyFans interview"]["recommend_cut"])

    def test_save_ranked_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "ranked.json"
            ranked = discover.discover(discover.SEED_CANDIDATES, output=out)
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(len(saved), len(ranked))
            self.assertEqual(saved[0]["title"], ranked[0]["title"])


if __name__ == "__main__":
    unittest.main()
