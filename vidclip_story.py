"""Offline transcript evidence and lightweight story heuristics for VidClip.

All scores are explainable lexical/timing signals, not semantic understanding or
predictions of audience performance. No model, network, or third-party package.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

@dataclass
class Cue:
    start: float
    end: float
    text: str

TIMESTAMP = re.compile(r"(?P<start>(?:\d{2}:)?\d{2}:\d{2}[,.]\d{3})\s*-->\s*(?P<end>(?:\d{2}:)?\d{2}:\d{2}[,.]\d{3})")
TAG = re.compile(r"<[^>]+>")
WORD = re.compile(r"[a-z0-9']+")
HOOK_TERMS = ("what happened", "here's why", "the reason", "watch what", "look at", "how did", "why would", "what if", "you won't believe")
TURN_TERMS = ("but then", "however", "suddenly", "instead", "then", "until", "changed", "realized", "discovered", "revealed")
PAYOFF_TERMS = ("turns out", "found out", "the result", "in the end", "that's when", "which meant", "because of that", "finally")
EMOTION_TERMS = ("scared", "angry", "crying", "shocked", "terrified", "furious", "worried", "upset", "surprised", "laughing", "screaming")
STOPWORDS = {"the","and","for","that","this","with","from","have","they","what","when","your","just","like","about","there","their","would","could","should","because","before","after","where","which","while","then","than","into","were","was","are","you","his","her","she","him"}

def _seconds(value: str) -> float:
    parts = value.replace(",", ".").split(":")
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + float(seconds)
    hours, minutes, seconds = parts
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)

def parse_subtitles(path: str | Path) -> list[Cue]:
    source = Path(path)
    if not source.is_file():
        raise ValueError("Transcript sidecar does not exist: " + str(source))
    lines = source.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    cues: list[Cue] = []
    index = 0
    while index < len(lines):
        match = TIMESTAMP.search(lines[index])
        if not match:
            index += 1
            continue
        start, end = _seconds(match.group("start")), _seconds(match.group("end"))
        index += 1
        body = []
        while index < len(lines) and lines[index].strip():
            body.append(lines[index].strip())
            index += 1
        clean = re.sub(r"\s+", " ", TAG.sub("", " ".join(body))).strip()
        if clean and end > start and end >= 0:
            cues.append(Cue(max(0.0, start), end, clean))
        index += 1
    cues.sort(key=lambda cue: (cue.start, cue.end))
    if not cues:
        raise ValueError("No valid subtitle cues found. Provide a timed SRT or WebVTT file.")
    return cues

def _window_cues(start: float, end: float, cues: Iterable[Cue]) -> list[Cue]:
    return [c for c in cues if c.end > start and c.start < end]

def _phrase_hits(text: str, phrases: tuple[str, ...]) -> int:
    # Count distinct phrases, longest first. Mask a matched phrase so a
    # shorter phrase inside it (e.g. "then" inside "but then") is not
    # counted as a second, separate signal from the same words.
    remaining = text
    hits = 0
    for phrase in sorted(phrases, key=len, reverse=True):
        if phrase in remaining:
            hits += 1
            remaining = remaining.replace(phrase, " " * len(phrase), 1)
    return hits

def score_transcript_window(start: float, end: float, cues: list[Cue]) -> dict:
    inside = _window_cues(start, end, cues)
    if not inside:
        return {"score": 0.0, "cue_count": 0, "signals": {},
                "evidence": [], "uncertainty": "No timed transcript overlaps this window.",
                "reasons": ["no transcript cues overlap this window"]}
    text = " ".join(c.text for c in inside)
    lower = text.lower()
    words = WORD.findall(lower)
    duration = max(1.0, end - start)
    covered = sum(max(0.0, min(end, c.end) - max(start, c.start)) for c in inside)
    coverage = min(1.0, covered / duration)
    density = min(1.0, len(words) / max(1.0, duration * 2.2))
    opening = " ".join(c.text for c in inside if c.start < start + 10.0).lower()
    hook_hits = _phrase_hits(opening, HOOK_TERMS)
    turn_hits = _phrase_hits(lower, TURN_TERMS)
    payoff_hits = _phrase_hits(lower, PAYOFF_TERMS)
    emotion_hits = _phrase_hits(lower, EMOTION_TERMS)
    questions, exclamations = text.count("?"), text.count("!")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    # A simple arc proxy: opening context, a transition, and a payoff/conclusion cue.
    has_setup = len(words) >= 35
    has_development = turn_hits > 0
    has_payoff = payoff_hits > 0
    arc_parts = sum((has_setup, has_development, has_payoff))
    signals = {
        "subtitle_coverage": round(coverage, 3), "word_density": round(density, 3),
        "opening_hook_phrase_hits": hook_hits, "story_turn_phrase_hits": turn_hits,
        "payoff_phrase_hits": payoff_hits, "emotion_word_hits": emotion_hits,
        "question_marks": questions, "exclamation_marks": exclamations,
        "sentence_count": len(sentences), "story_arc_signals": arc_parts,
        "cue_count": len(inside),
    }
    score = 100.0 * (
        .20 * coverage + .15 * density + .15 * min(1.0, hook_hits / 2.0)
        + .15 * min(1.0, turn_hits / 2.0) + .15 * min(1.0, payoff_hits / 2.0)
        + .10 * min(1.0, emotion_hits / 2.0)
        + .05 * min(1.0, questions / 2.0) + .05 * min(1.0, exclamations / 2.0)
    )
    reasons = [f"{len(inside)} timed transcript cues", f"{coverage:.0%} transcript-time coverage"]
    if hook_hits: reasons.append("opening hook phrase signal")
    if has_development: reasons.append("story-transition phrase signal")
    if has_payoff: reasons.append("payoff/conclusion phrase signal")
    if not has_payoff: reasons.append("no explicit payoff phrase detected")
    excerpts = []
    for cue in inside:
        snippet = cue.text.strip()
        if snippet and snippet not in excerpts:
            excerpts.append(snippet[:220])
        if len(excerpts) == 3:
            break
    uncertainty = ("Lexical and timing heuristics only; they cannot verify that the story is complete or that the transcript is accurate."
                   if arc_parts < 3 else
                   "Setup/transition/payoff wording was detected; human review is still needed to confirm context and completeness.")
    evidence_cues = []
    for cue in inside:
        overlap_start = max(start, cue.start)
        overlap_end = min(end, cue.end)
        if overlap_end <= overlap_start:
            continue
        evidence_cues.append({
            "start": round(overlap_start, 3),
            "end": round(overlap_end, 3),
            "text": cue.text,
        })
    return {"score": round(score, 1), "cue_count": len(inside), "signals": signals,
            "evidence": excerpts, "evidence_text": text, "evidence_cues": evidence_cues,
            "uncertainty": uncertainty, "reasons": reasons}

def validate_candidate_evidence(candidate, cues: list[Cue]) -> dict:
    """Rebuild evidence against the candidate's final export window.

    Evidence intervals are clipped to the exported window, and only transcript
    cues that overlap that window can contribute text or story signals.
    """
    result = score_transcript_window(candidate.start, candidate.end, cues)
    for item in result.get("evidence_cues", []):
        if not (candidate.start <= item["start"] < item["end"] <= candidate.end):
            raise ValueError("Transcript evidence falls outside the final clip window.")
    candidate.story_score = result["score"]
    candidate.story_analysis = result
    candidate.reasons.extend(r for r in result["reasons"] if r not in candidate.reasons)
    return result

def attach_transcript_scores(candidates, cues) -> None:
    for candidate in candidates:
        validate_candidate_evidence(candidate, cues)

def transcript_similarity(a: str, b: str) -> float:
    """Blend token Jaccard and word-trigram overlap to catch paraphrase-adjacent repeats."""
    def tokens(value: str) -> list[str]:
        return [w for w in WORD.findall(value.lower()) if w not in STOPWORDS and len(w) > 2]
    left, right = tokens(a), tokens(b)
    if not left or not right:
        return 0.0
    sa, sb = set(left), set(right)
    jaccard = len(sa & sb) / max(1, len(sa | sb))
    def grams(items: list[str]) -> set[tuple[str, ...]]:
        return set(zip(items, items[1:], items[2:])) if len(items) >= 3 else set()
    ga, gb = grams(left), grams(right)
    trigram = len(ga & gb) / max(1, len(ga | gb)) if ga and gb else 0.0
    return round(.55 * jaccard + .45 * trigram, 4)

def is_near_duplicate(a: str, b: str, threshold: float = .62) -> bool:
    if not a.strip() or not b.strip():
        return False
    return transcript_similarity(a, b) >= threshold
