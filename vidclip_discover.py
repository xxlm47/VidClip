#!/usr/bin/env python3
"""Source discovery for VidClip: score candidate sources before cutting.

This implements the picker from ``how-to-pick-next-clips.md`` as code.
It does NOT scrape TikTok or YouTube and it does not call any API.
The user supplies a candidate list (JSON or CSV); VidClip scores it,
ranks it, flags anything already posted, and saves the ranked result.

Scoring (from the picker doc): each candidate gets 1-5 on five tests:

- hook in the first 10 seconds
- clear story in 60-90 seconds
- visual variety
- stakes / emotion
- searchable name / place

Total is out of 25. Cut only if the total is 18 or more.
A score is a human judgement recorded in the candidate file, not a
measurement VidClip makes from the video itself.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

CRITERIA = (
    "hook_first_10s",
    "clear_story_60_90s",
    "visual_variety",
    "stakes_emotion",
    "searchable_name_place",
)

# Column/field aliases accepted in CSV and JSON candidate files.
CRITERION_ALIASES = {
    "hook_first_10s": ("hook_first_10s", "hook", "hook_in_first_10s"),
    "clear_story_60_90s": ("clear_story_60_90s", "story", "clear_story"),
    "visual_variety": ("visual_variety", "visual", "variety"),
    "stakes_emotion": ("stakes_emotion", "stakes", "emotion"),
    "searchable_name_place": ("searchable_name_place", "searchable", "search"),
}

CUT_THRESHOLD = 18
MAX_TOTAL = 25

# Seed candidates from how-to-pick-next-clips.md (Dec 5, 2026).
# The scores below are EXAMPLE scores consistent with the doc's
# "High / Medium" guesses, not measured values. Re-score them yourself
# before cutting; the doc's own rule is cut only at 18+/25.
SEED_CANDIDATES: List[Dict[str, Any]] = [
    {"title": "Chrys Part 4 - Aftermath", "source": "Dire Trip, 10:59-12:16",
     "duration": "77.6s", "hook_line": "They Raised $16,228 for His Funeral",
     "notes": "GoFundMe $16,228, funeral. Ready, not posted yet.",
     "scores": {"hook_first_10s": 4, "clear_story_60_90s": 5, "visual_variety": 4,
                "stakes_emotion": 5, "searchable_name_place": 4}},
    {"title": "Chrys Part 5 - Evidence", "source": "Dire Trip, 8:14-9:38",
     "duration": "84.9s", "hook_line": "It Started as a Fight. Then Someone Pulled a Gun.",
     "notes": "Fight, gun, shell casing. Ready, not posted yet.",
     "scores": {"hook_first_10s": 5, "clear_story_60_90s": 5, "visual_variety": 4,
                "stakes_emotion": 5, "searchable_name_place": 4}},
    {"title": "Chrys Part 6 - Beginning", "source": "Dire Trip, 0:00-1:25",
     "duration": "85.3s", "hook_line": "Two Mugshots. One Beach. One Life Lost.",
     "notes": "Intro, mugshots. Ready, not posted yet.",
     "scores": {"hook_first_10s": 4, "clear_story_60_90s": 4, "visual_variety": 3,
                "stakes_emotion": 4, "searchable_name_place": 4}},
    {"title": "Sauce Walka Part 5 - OnlyFans interview", "source": "Sauce source, ~932-1016s",
     "duration": "84s", "hook_line": "I've never had a job",
     "notes": "Transcribed, not cut.",
     "scores": {"hook_first_10s": 4, "clear_story_60_90s": 3, "visual_variety": 3,
                "stakes_emotion": 3, "searchable_name_place": 4}},
    {"title": "Sauce Walka Part 6 - Law explainer", "source": "Sauce source, ~1407-1498s",
     "duration": "91s", "hook_line": "Federal law, 10-to-life / 15-to-life, no parole",
     "notes": "Transcribed, not cut.",
     "scores": {"hook_first_10s": 3, "clear_story_60_90s": 4, "visual_variety": 3,
                "stakes_emotion": 5, "searchable_name_place": 4}},
    {"title": "Next bodycam series", "source": "Find a new bodycam story like Wife Shoots Husband",
     "duration": "", "hook_line": "",
     "notes": "To find. Bodycam / shocking-hook footage has pulled the most views on this account so far.",
     "scores": {"hook_first_10s": 4, "clear_story_60_90s": 3, "visual_variety": 3,
                "stakes_emotion": 4, "searchable_name_place": 3}},
]


def _validate_scores(scores: Dict[str, Any], title: str) -> Dict[str, int]:
    cleaned: Dict[str, int] = {}
    for criterion in CRITERIA:
        if criterion not in scores:
            raise ValueError(
                "Candidate {!r} is missing a score for {!r} (need 1-5 on all five tests).".format(title, criterion))
        try:
            value = int(scores[criterion])
        except (TypeError, ValueError):
            raise ValueError(
                "Candidate {!r}: score for {!r} must be a whole number 1-5.".format(title, criterion)) from None
        if value < 1 or value > 5:
            raise ValueError(
                "Candidate {!r}: score for {!r} must be 1-5, got {}.".format(title, criterion, value))
        cleaned[criterion] = value
    return cleaned


def score_candidate(candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Score one candidate dict; returns it with scores/total/recommendation."""
    title = str(candidate.get("title") or "").strip()
    if not title:
        raise ValueError("Every candidate needs a title.")
    raw = candidate.get("scores") or {}
    # Allow flat score fields (e.g. CSV columns) as well as a nested dict.
    merged = dict(raw)
    for criterion, aliases in CRITERION_ALIASES.items():
        if criterion not in merged:
            for alias in aliases:
                if alias in candidate and candidate[alias] not in (None, ""):
                    merged[criterion] = candidate[alias]
                    break
    scores = _validate_scores(merged, title)
    total = sum(scores.values())
    result = dict(candidate)
    result["title"] = title
    result["scores"] = scores
    result["total"] = total
    result["recommend_cut"] = total >= CUT_THRESHOLD
    result["verdict"] = "CUT" if total >= CUT_THRESHOLD else "SKIP"
    return result


def _normalise_title(title: str) -> str:
    return " ".join(str(title).strip().lower().split())


def load_candidates(path: Path) -> List[Dict[str, Any]]:
    """Load a candidate list from a JSON list file or a CSV file."""
    path = Path(path)
    if not path.is_file():
        raise RuntimeError("Candidate file does not exist: " + str(path))
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Candidate JSON must be a list of objects.")
        return [dict(item) for item in data]
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as handle:
            return [dict(row) for row in csv.DictReader(handle)]
    raise ValueError("Candidate file must be .json or .csv, got " + path.suffix)


def load_posted_titles(path: Optional[Path]) -> set:
    """Read a posted list if present: JSON list, CSV with a title column,
    or plain text with one title per line. Returns normalised titles."""
    if path is None:
        return set()
    path = Path(path)
    if not path.is_file():
        return set()
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("posted", [])
        return {_normalise_title(item.get("title", item) if isinstance(item, dict) else item)
                for item in items if str(item).strip()}
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        titles = set()
        for row in rows:
            for key in ("title", "Title", "name", "video"):
                if row.get(key):
                    titles.add(_normalise_title(row[key]))
                    break
        return titles
    return {_normalise_title(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def rank_candidates(candidates: List[Dict[str, Any]],
                    posted_titles: Optional[set] = None) -> List[Dict[str, Any]]:
    """Score, flag already-posted, and rank candidates (total desc, title asc)."""
    posted = posted_titles or set()
    scored = [score_candidate(c) for c in candidates]
    for item in scored:
        item["already_posted"] = _normalise_title(item["title"]) in posted
        if item["already_posted"]:
            item["recommend_cut"] = False
            item["verdict"] = "ALREADY POSTED"
    scored.sort(key=lambda c: (-c["total"], c["title"].lower()))
    for rank, item in enumerate(scored, 1):
        item["rank"] = rank
    return scored


def save_ranked(ranked: List[Dict[str, Any]], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ranked, indent=2), encoding="utf-8")
    return path


def discover(candidates: List[Dict[str, Any]], posted_titles: Optional[set] = None,
             output: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Rank candidates and optionally save the ranked JSON. Returns ranked list."""
    ranked = rank_candidates(candidates, posted_titles)
    if output is not None:
        save_ranked(ranked, output)
    return ranked
