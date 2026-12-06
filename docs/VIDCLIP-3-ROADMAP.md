# VidClip 3.0 development milestones

This roadmap tracks the approved Exit the Loop production-tool scope. A checkbox is marked complete only when the feature exists in the repository and has meaningful validation.

## Permanent publishing constraints

- [x] Hard minimum exported duration: 60 seconds.
- [x] Default target duration: 90–120 seconds.
- [x] Maximum requested clips per source: six.
- [x] Adaptive output: fewer than six when fewer candidates qualify.
- [x] Never pad a clip or export a clip below the configured minimum.
- [x] Validate the rendered file with FFprobe after export.
- [x] Subtitles remain disabled by default.
- [x] Optional scene-change evidence is recorded independently from audio/transcript scores.

## Milestone 1 — Reliable clipping foundation

- [x] Six-clip maximum and six-clip default.
- [x] Enforce the 60-second hard floor in argument validation.
- [x] Keep 90–120 seconds as the default duration target.
- [x] Apply an explicit minimum-evidence threshold.
- [x] Allow adaptive output counts rather than forcing the requested maximum.
- [x] Add optional FFmpeg scene-change analysis.
- [x] Record scene evidence separately; do not describe scene changes as semantic understanding.
- [x] Add unit coverage for the duration and clip-count rules.
- [ ] Run the complete test suite in a clean Android/Termux environment.
- [ ] Run an end-to-end render test against a licensed/public-domain fixture.

## Milestone 2 — Transcript and story-aware ranking

Existing foundations:
- [x] Parse timed SRT/WebVTT transcript cues.
- [x] Support optional local whisper.cpp transcription when the user supplies a model.
- [x] Calculate transparent lexical signals for transcript coverage, word density, hook/payoff phrases and punctuation.
- [x] Preserve technical and transcript scores separately in reports.

Remaining work:
- [ ] Improve transcript segmentation so candidate boundaries align with complete sentences and speaker turns.
- [x] Add transparent story-structure heuristics for setup, development, payoff and conclusion (lexical evidence only).
- [x] Detect repeated/near-duplicate transcript segments across different timestamps.
- [ ] Add optional local semantic model integration with no mandatory model download or API.
- [x] Add transcript evidence excerpts and uncertainty notes to transcript-backed ranking decisions.
- [ ] Make silent-video candidates reviewable without pretending they have audio evidence.

## Milestone 3 — Commentary and publishing package

- [ ] Generate multiple opening-hook drafts grounded in transcript evidence.
- [ ] Generate narration/commentary drafts that clearly separate source facts from editorial framing.
- [ ] Add optional local text-to-speech provider support.
- [ ] Support user-recorded voiceover and simple audio alignment.
- [ ] Improve title, caption and hashtag generation; never invent names, dates or case outcomes.
- [ ] Add source URLs/attribution fields and a fact-check checklist.
- [ ] Add reusable Exit the Loop branding presets.

## Milestone 4 — Editing and review

- [ ] Generate branded cover images and editable headline text.
- [ ] Add optional subject-aware vertical reframing; retain safe center-crop fallback.
- [ ] Add optional audio normalization and narration ducking.
- [ ] Keep subtitles optional and off by default.
- [ ] Build a lightweight local review interface for preview, keep/reject and export.
- [ ] Add safe job queueing, resume/retry, and temporary-file cleanup.
- [ ] Add batch processing with resource limits suitable for Android devices.

## Milestone 5 — Analytics and feedback

- [ ] Add manual analytics import/entry for views, average watch time, completion, shares, saves, comments and followers gained.
- [ ] Compare performance by topic, hook, duration and format.
- [ ] Recommend future experiments from observed results, not unsupported virality predictions.
- [ ] Export a weekly production/performance report.

## Quality and release gates

Before a milestone is called complete:
1. Unit tests pass.
2. A clean install path is documented.
3. The feature works without paid APIs.
4. Android memory/CPU impact is considered.
5. Errors are actionable and do not destroy source media.
6. Reports distinguish measured evidence, heuristics and human review.
7. A real media fixture validates the export path when relevant.

## Rights, safety and editorial standards

VidClip is an editing and analysis tool, not a source of republication rights. Users must have permission to use the footage. Allegations must not be presented as convictions; names, dates, locations and legal outcomes require verification. The tool must not fabricate details to fill narration or metadata.
