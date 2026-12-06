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
- [x] Linux real-video export and FFprobe audit completed on the supplied 17:09 source (six exports, each at least 90 seconds).
- [ ] Run the complete test suite in a clean Android/Termux environment.
- [ ] Run an end-to-end render test against a licensed/public-domain fixture.
- [ ] Validate a vertical 9:16 export preset on real output.

## Milestone 2 — Transcript and story-aware ranking

Existing foundations:
- [x] Parse timed SRT/WebVTT transcript cues.
- [x] Support optional local whisper.cpp transcription when the user supplies a model.
- [x] Calculate transparent lexical signals for transcript coverage, word density, hook/payoff phrases and punctuation.
- [x] Preserve technical and transcript scores separately in reports.
- [x] Add sentence-boundary snapping and recompute technical/story evidence after snapping (verified in supplied real-run log).
- [x] Add transcript evidence excerpts and uncertainty notes to transcript-backed ranking decisions.
- [x] Detect repeated/near-duplicate transcript segments across different timestamps.

Remaining work:
- [ ] Validate the new evidence-window and story-first implementation with the full automated suite and targeted regressions.
- [ ] Improve candidate generation/ranking so story importance can outweigh raw audio activity and important low-activity sections are not missed.
- [ ] Ensure candidate coverage across the full source, including transitions between high-scoring windows.
- [ ] Clamp every evidence timestamp to its final snapped/exported clip window; verify evidence text belongs to that window.
- [ ] Audit duplicate comparisons for same-start/different-end candidates and avoid dropping distinct story beats.
- [ ] Add optional local semantic model integration with no mandatory model download or API.
- [ ] Make silent-video candidates reviewable without pretending they have audio evidence.

## Milestone 3 — Commentary and publishing package

- [ ] Generate complete, readable clip-specific titles from verified in-window evidence.
- [ ] Generate relevant hashtags from the actual clip topic; filter transcript recognition noise and unrelated tags.
- [ ] Add metadata quality gates for truncated titles, malformed text, unsupported names/dates and generic tags.
- [ ] Generate multiple opening-hook drafts grounded in transcript evidence.
- [ ] Generate narration/commentary drafts that clearly separate source facts from editorial framing.
- [ ] Add optional local text-to-speech provider support.
- [ ] Support user-recorded voiceover and simple audio alignment.
- [ ] Add source URLs/attribution fields and a fact-check checklist.
- [ ] Add reusable Exit the Loop branding presets.

## Milestone 4 — Editing and review

- [ ] Export a TikTok-ready 9:16 version with safe reframing; current supplied real-run exports were 854×480 landscape.
- [ ] Add optional subject-aware vertical reframing; retain safe center-crop fallback.
- [ ] Add optional audio normalization and narration ducking.
- [ ] Keep generated subtitles optional and off by default; source-burned text cannot be removed by disabling generated subtitles.
- [ ] Build a lightweight local review interface for preview, keep/reject and export.
- [ ] Add safe job queueing, resume/retry, and temporary-file cleanup.
- [ ] Add batch processing with resource limits suitable for Android devices.

## Milestone 5 — Analytics and feedback

- [ ] Add manual analytics import/entry for views, average watch time, completion, shares, saves, comments and followers gained.
- [ ] Compare performance by topic, hook, duration and format.
- [ ] Recommend future experiments from observed results, not unsupported virality predictions.
- [ ] Export a weekly production/performance report.

## Supplied real-video validation record

The following records what was actually checked on the supplied 1,029.155-second source. It is validation evidence, not a claim that the release is ready.

- Automated suite: 59 tests reported passing in the supplied test output.
- Transcript-to-export integration: passed using real project modules and a synthetic 180-second fixture; this is not Android testing.
- Real-video Linux CLI run: six clips selected; snapped boundaries and post-snap technical/story rescoring reported for 12 candidates.
- FFprobe audit: all six MP4s were H.264 video + AAC audio, 854×480 at 30 fps, stereo 44.1 kHz, and at least 90 seconds long.
- Actual durations: 92.7667, 90.8663, 90.4660, 90.0000, 90.0000, and 90.0000 seconds.
- Visual review: all six files were supplied; sampled frames were inspected. This is not equivalent to full playback review of every clip.
- Human-editor comparison identified missed opening context (0–45 seconds) and a significant story segment (448–495 seconds). Clip 2 was a new selection needing editorial judgment.
- A reported payoff evidence timestamp at 478 seconds fell outside clip 4's exported 495–585 second window. Evidence-window correctness must be fixed and regression-tested.
- Supplied title/hashtag output contained truncated titles, garbled wording and weak/unrelated tags. Publishing metadata is not acceptable for release.
- Supplied exports were landscape 854×480, not vertical 9:16.
- Android/Termux validation was not performed. The real-run log also reported that copying to Android shared storage was skipped because storage permission was not configured.
- A subsequent per-clip report audit was supplied for all six clips. Reported clip windows/durations: 01 45.00–137.76 (92.76s), 02 224.14–315.00 (90.86s), 03 357.89–448.34 (90.45s), 04 495.00–585.00 (90.00s), 05 675.00–765.00 (90.00s), 06 855.00–945.00 (90.00s). These agree with the earlier FFprobe durations to rounding.
- Evidence-window audit: clips 1, 2, 3, 5 and 6 have reported evidence timestamps inside their windows. Clip 4 has payoff and hook/payoff evidence at 478.0s, outside its 495.0–585.0s export. This is a confirmed report defect and release blocker.
- Clip 1 story score is 36.7; only setup is detected (1/4 phases), with four overlapping transcript cues and thin evidence. It is flagged for review.
- Clip 2 story score is 59.3, but the supplied evidence excerpt contains garbled recognition text ("尓ty"); no development phrase was found. The report repeats one timestamp for setup/payoff/hook-payoff evidence, so phase labels should not be mistaken for independently verified story beats.
- Clip 3 story score falls from 51.3 to 46.3 after snapping. Its report says phase order is not setup → development → payoff → conclusion, and only three transcript cues overlap the window. The supplied excerpt contains recognition noise.
- Clip 4 story score is 34.9 and has no in-window story evidence in the supplied audit.
- Clip 5 story score is 41.3; setup and development were not detected.
- Clip 6 story score is 53.9; setup is not detected and phase order is reported out of order.
- Duplicate suppression removed 25 candidates at threshold 0.60. Several decisions are close to the threshold (0.601 and 0.615), and some compare overlapping windows with different boundaries. This warrants review against story-beat preservation; the supplied data alone does not prove each removal was wrong.
- The audit therefore confirms that valid durations and in-window evidence for five clips do not establish coherent story arcs. Story-phase phrase counts are lexical indicators only; transcript recognition errors and sparse cue coverage can mislead them.
- The user reports that the complete 57,849-byte report.json was supplied twice; the review-system preview truncated it, prompting split-file delivery. The intact file is available in the user's workspace at ~/workspace/your_files/vidclip_real_chrys/report.json, but that local path is not directly accessible from this GitHub review session. The six clip summaries and duplicate-removal list from the supplied remainder audit are recorded above; fields not independently inspected here remain unaudited.

## Implementation update — evidence and story-first selection

Code changes are now present on `feat/vidclip-3-exit-loop`:
- Transcript evidence is rebuilt against each selected clip's final export boundaries. Evidence intervals are clipped to the window, and cues entirely outside it do not contribute to the score or evidence text.
- Low-activity windows remain eligible for transcript-backed scoring instead of being discarded before transcript analysis. Windows with no active audio remain technically unscored.
- When transcript cues overlap a candidate, selection and the importance threshold now weight story evidence at 75% and technical activity at 25%. Without transcript evidence, technical ranking remains in effect.
- Regression tests were added for the 478-second evidence / 495–585-second clip defect, boundary clipping, quiet-window retention and transcript-led ranking.

**Validation status:** tests have been added but have not yet been executed in this update. These changes are in progress, not a release gate pass. Android/Termux and real-video revalidation remain outstanding.

## Quality and release gates

Before a milestone is called complete:
1. Unit tests pass.
2. A clean install path is documented.
3. The feature works without paid APIs.
4. Android memory/CPU impact is considered.
5. Errors are actionable and do not destroy source media.
6. Reports distinguish measured evidence, heuristics and human review.
7. A real media fixture validates the export path when relevant.
8. Final report boundaries, durations, evidence timestamps and evidence text match the exported files.
9. Publishing titles and hashtags pass content-quality checks.
10. Full playback review and Android/Termux testing are recorded separately from Linux/synthetic tests.

## Current release decision

**Not release-ready. Keep PR #5 in draft.** Duration and codec checks pass, but story selection, evidence timestamp correctness, publishing metadata, vertical output, complete report audit, full playback review and Android/Termux validation remain open.

## Rights, safety and editorial standards

VidClip is an editing and analysis tool, not a source of republication rights. Users must have permission to use the footage. Allegations must not be presented as convictions; names, dates, locations and legal outcomes require verification. The tool must not fabricate details to fill narration or metadata.
