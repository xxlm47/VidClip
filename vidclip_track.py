#!/usr/bin/env python3
"""TikTok tracking and gamification for VidClip (@exittheloop).

IMPORTANT — no live TikTok access: TikTok offers no official
personal-account stats API usable here, and the Dec 5, 2026 live check
hit a login prompt after a few videos. VidClip does NOT fetch views,
followers, or likes from TikTok. Snapshots are entered by hand, from a
stats file, or from CLI arguments (the dashboard / cron re-check
supplies them). Everything here — points, levels, streaks, badges —
is computed from those recorded snapshots only, so it can never be
mistaken for live data.

Seed baseline (verified Dec 5, 2026 live check):
  204 followers, 4,397 total likes.
  Chrys Part 1: 26 views, Part 2: 32, Part 3: 29 (all 0 likes/comments).
  Sauce Walka Part 1: 39 views, Part 2: 43, Part 3: 50, Part 4: 37
  (all 0 likes/comments).
  Best video: Tommy G drone, 1,114 views, 16 likes.

Gamification (computed from snapshots only):
  Points: 10 per posted clip + 1 per 10 views (all videos in the
  latest snapshot) + 5 per new follower above the 204 baseline.
  Levels: 1 at 0 points, 2 at 100, 3 at 250, 4 at 500, 5 at 1000, 6 at 2000.
  Streaks: consecutive calendar days with at least one post.
  Badges: First 100 views on a clip, Breakout 500 views,
  250 followers, 500 followers, 7-day posting streak.

State is a local JSON file (default under the output dir, overridable
with --state). Nothing leaves the machine.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

ACCOUNT = "@exittheloop"
BASELINE_DATE = "2026-12-05"
BASELINE_FOLLOWERS = 204
BASELINE_LIKES = 4397

LEVELS = ((1, 0), (2, 100), (3, 250), (4, 500), (5, 1000), (6, 2000))

BADGES = (
    ("First 100 views on a clip", "any video reaches 100 views"),
    ("Breakout 500 views", "any video reaches 500 views"),
    ("250 followers", "account reaches 250 followers"),
    ("500 followers", "account reaches 500 followers"),
    ("7-day posting streak", "post on 7 consecutive days"),
)

SEED_VIDEOS: Dict[str, Dict[str, int]] = {
    "Chrys Part 1": {"views": 26, "likes": 0, "comments": 0},
    "Chrys Part 2": {"views": 32, "likes": 0, "comments": 0},
    "Chrys Part 3": {"views": 29, "likes": 0, "comments": 0},
    "Sauce Walka Part 1": {"views": 39, "likes": 0, "comments": 0},
    "Sauce Walka Part 2": {"views": 43, "likes": 0, "comments": 0},
    "Sauce Walka Part 3": {"views": 50, "likes": 0, "comments": 0},
    "Sauce Walka Part 4": {"views": 37, "likes": 0, "comments": 0},
    "Tommy G drone": {"views": 1114, "likes": 16, "comments": 0},
}

# All seven series clips were observed live on Dec 5, 2026; the Tommy G
# video is older (Nov 11). Post dates are only used for streaks, and only
# the Dec 5 date is verified here, so the seeded streak is 1 day.
SEED_POSTS: List[Dict[str, str]] = [
    {"title": title, "date": BASELINE_DATE}
    for title in ("Chrys Part 1", "Chrys Part 2", "Chrys Part 3",
                  "Sauce Walka Part 1", "Sauce Walka Part 2",
                  "Sauce Walka Part 3", "Sauce Walka Part 4")
]


def seed_snapshot() -> Dict[str, Any]:
    return {"date": BASELINE_DATE, "followers": BASELINE_FOLLOWERS,
            "total_likes": BASELINE_LIKES,
            "videos": {k: dict(v) for k, v in SEED_VIDEOS.items()}}


def seed_state() -> Dict[str, Any]:
    return {"account": ACCOUNT,
            "baseline": seed_snapshot(),
            "snapshots": [seed_snapshot()],
            "posts": [dict(p) for p in SEED_POSTS]}


def load_state(path: Path) -> Dict[str, Any]:
    path = Path(path)
    if not path.is_file():
        return seed_state()
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state: Dict[str, Any], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    return path


def latest_snapshot(state: Dict[str, Any]) -> Dict[str, Any]:
    snapshots = state.get("snapshots") or [state.get("baseline") or seed_snapshot()]
    return snapshots[-1]


def total_views(snapshot: Dict[str, Any]) -> int:
    return sum(int(v.get("views", 0)) for v in (snapshot.get("videos") or {}).values())


def posted_clip_count(state: Dict[str, Any]) -> int:
    titles = {p.get("title") for p in state.get("posts", []) if p.get("title")}
    return len(titles)


def compute_points(state: Dict[str, Any]) -> int:
    snap = latest_snapshot(state)
    followers_gain = max(0, int(snap.get("followers", 0)) - BASELINE_FOLLOWERS)
    return (10 * posted_clip_count(state)
            + total_views(snap) // 10
            + 5 * followers_gain)


def level_for_points(points: int) -> int:
    level = 1
    for value, threshold in LEVELS:
        if points >= threshold:
            level = value
    return level


def _parse_date(value: str) -> date:
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def posting_streak(state: Dict[str, Any]) -> int:
    """Longest run of consecutive calendar days with at least one post."""
    days = set()
    for post in state.get("posts", []):
        try:
            days.add(_parse_date(post["date"]))
        except (KeyError, TypeError, ValueError):
            continue
    if not days:
        return 0
    best = run = 1
    for day in sorted(days):
        if day - timedelta(days=1) in days:
            run += 1
            best = max(best, run)
        else:
            run = 1
    return best


def earned_badges(state: Dict[str, Any]) -> List[str]:
    snap = latest_snapshot(state)
    videos = snap.get("videos") or {}
    max_views = max((int(v.get("views", 0)) for v in videos.values()), default=0)
    followers = int(snap.get("followers", 0))
    earned = []
    if max_views >= 100:
        earned.append("First 100 views on a clip")
    if max_views >= 500:
        earned.append("Breakout 500 views")
    if followers >= 250:
        earned.append("250 followers")
    if followers >= 500:
        earned.append("500 followers")
    if posting_streak(state) >= 7:
        earned.append("7-day posting streak")
    return earned


def next_badge(state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """First unearned badge, with progress towards it, or None if all earned."""
    snap = latest_snapshot(state)
    videos = snap.get("videos") or {}
    max_views = max((int(v.get("views", 0)) for v in videos.values()), default=0)
    followers = int(snap.get("followers", 0))
    earned = set(earned_badges(state))
    progress = {
        "First 100 views on a clip": "{}/100 views on best clip".format(max_views),
        "Breakout 500 views": "{}/500 views on best clip".format(max_views),
        "250 followers": "{}/250 followers".format(followers),
        "500 followers": "{}/500 followers".format(followers),
        "7-day posting streak": "{}/7-day streak".format(posting_streak(state)),
    }
    for name, rule in BADGES:
        if name not in earned:
            return {"name": name, "rule": rule, "progress": progress[name]}
    return None


def snapshot_diff(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
    """Follower/like deltas and per-video view deltas between two snapshots."""
    old_videos = old.get("videos") or {}
    new_videos = new.get("videos") or {}
    per_video = {}
    for title, video in new_videos.items():
        views = int(video.get("views", 0))
        previous = int((old_videos.get(title) or {}).get("views", 0))
        per_video[title] = {"views": views, "views_change": views - previous,
                            "likes": int(video.get("likes", 0)),
                            "comments": int(video.get("comments", 0))}
    return {"date_from": old.get("date"), "date_to": new.get("date"),
            "followers_change": int(new.get("followers", 0)) - int(old.get("followers", 0)),
            "total_likes_change": int(new.get("total_likes", 0)) - int(old.get("total_likes", 0)),
            "total_views_change": total_views(new) - total_views(old),
            "new_videos": sorted(set(new_videos) - set(old_videos)),
            "videos": per_video}


def add_snapshot(state: Dict[str, Any], snapshot: Dict[str, Any]) -> Dict[str, Any]:
    if not snapshot.get("date"):
        raise ValueError("A snapshot needs a date (YYYY-MM-DD).")
    _parse_date(snapshot["date"])
    state.setdefault("snapshots", []).append(snapshot)
    return state


def build_report(state: Dict[str, Any]) -> Dict[str, Any]:
    points = compute_points(state)
    snap = latest_snapshot(state)
    return {"account": state.get("account", ACCOUNT),
            "as_of": snap.get("date"),
            "followers": snap.get("followers"),
            "total_likes": snap.get("total_likes"),
            "total_views": total_views(snap),
            "posted_clips": posted_clip_count(state),
            "points": points,
            "level": level_for_points(points),
            "posting_streak_days": posting_streak(state),
            "badges_earned": earned_badges(state),
            "next_badge": next_badge(state)}


def format_report(report: Dict[str, Any]) -> str:
    lines = [
        "VidClip track — {} (as of {})".format(report["account"], report["as_of"]),
        "Followers: {} | Total likes: {} | Total views: {} | Posted clips: {}".format(
            report["followers"], report["total_likes"], report["total_views"], report["posted_clips"]),
        "Points: {} | Level: {} | Posting streak: {} day(s)".format(
            report["points"], report["level"], report["posting_streak_days"]),
        "Badges earned ({}): {}".format(
            len(report["badges_earned"]),
            ", ".join(report["badges_earned"]) if report["badges_earned"] else "none yet"),
    ]
    nxt = report["next_badge"]
    if nxt:
        lines.append("Next badge: {} — {} ({})".format(nxt["name"], nxt["rule"], nxt["progress"]))
    else:
        lines.append("Next badge: all badges earned.")
    lines.append("Note: snapshots are entered by hand / from a stats file. "
                 "VidClip does not fetch live TikTok data.")
    return "\n".join(lines)
