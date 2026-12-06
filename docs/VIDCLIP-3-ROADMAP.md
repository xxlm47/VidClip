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

**Local-only test note (Dec 5, 2026):** the automated suite for this implementation was executed locally on commit `cc18e9c` (35 tests passing). That commit and the preceding test-fix commit `82992f6` are local-only and have **not** been pushed to GitHub. The GitHub branch head remains `703ec09`, so the test execution above is not a validation of the GitHub branch head.

## Real-video audit — integrated remote line (local-only candidate `cc18e9c`)

This audit ran on Dec 5, 2026 against the same 1,029.155-second Chrys source and the same 45-cue Whisper-tiny transcript used for the earlier local-line run, so the two implementations are directly comparable. It was run on local-only commit `cc18e9c` (remote branch head `703ec09` plus local-only commits `82992f6` and `cc18e9c`). **Those two commits have not been pushed; this documentation update does not change the GitHub code branch.**

Clip table (report.json vs FFprobe — all durations match exactly):

| Clip | Window | Duration | Score | Story |
| --- | --- | --- | --- | --- |
| 01 | 0.00–90.00s | 90.00s | 85.9 | 31.2 |
| 02 | 135.00–225.00s | 90.00s | 91.4 | 46.3 |
| 03 | 270.00–390.00s | 120.00s | 80.0 | 42.0 |
| 04 | 405.00–525.00s | 120.00s | 77.6 | 49.8 |
| 05 | 630.00–720.00s | 90.00s | 93.3 | 42.1 |
| 06 | 855.00–945.00s | 90.00s | 89.6 | 51.6 |

All six pass the 6-clip maximum, the 60-second floor, and the 90–120-second target. All are 854×480 H.264 at 30 fps with AAC stereo 44.1 kHz, export QA valid. Total exported: 600s (local line: 544s). Windows are grid-aligned 90/120-second blocks — this line has no sentence-boundary snapping, so clips start and end mid-sentence.

Findings:

| Finding | Result |
| --- | --- |
| Exported clips | 6 |
| Evidence intervals | 34/34 inside final boundaries |
| Opening 0–45s | Fixed |
| Gap 448–495s | Fixed |
| Shooting sequence 525–630s | Still missed |
| P1/P5 | Weaker |
| Titles | Not ready for publication |

- **Evidence-window validation: PASS.** All 34 evidence cues fall inside their clip windows; boundary cues are clipped to the window. The old Clip 4 payoff evidence at 478s is now inside this line's Clip 4 (405–525s). **Passing evidence-window validation does not establish editorial quality.**
- **Previously missed sections: fixed.** The 448–495s confrontation stretch is fully covered (75s vs 29s in the local line) and the 0–45s opening is fully covered (85s vs 40s).
- **The shooting, 525–630s: still missed.** Fight escalation, the gun, Chris running, and surveillance footage are in no clip in this line. The local line covered 495–585s of it. Transcript cues at 532–561s are heavily garbled, which likely sank that window's scores.
- **P1 and P5: weaker.** P1 bio coverage 32s (local: 75s, cut off at 90s); P5 evidence coverage 31s (local: 83s). Total human-window coverage is effectively tied: 361s vs 365s for the local line — the distribution flipped, not the total.
- **Story signal: same-to-weaker.** Story scores 31.2–51.6 (local: 34.9–59.3); payoff hits 0 in 5 of 6 clips, hook hits 0 in all 6. Still lexical-only, still audio-driven despite the 0.75 story ranking weight.
- **Titles and hashtags: not ready for publication.** Clip 2 and Clip 4 titles are garbled Whisper corruption, all six titles are truncated mid-sentence, and hashtags are generic or wrong (#Education, #Money, #Really, #Bodycam on a GoFundMe tribute).
- **Duplicate suppression: cannot be compared.** This line's report.json records no duplicate-detection section — no removals, no similarities, no candidate count. That is a reporting gap, not proof of a defect.
- **Playback:** frame check only (18 sampled frames, all real varied footage, no black/frozen frames). No clip was watched end-to-end; pacing and coherence within each window are not established.

**Verdict:** this line fixes exactly what it was built to fix (evidence outside boundaries) and two coverage gaps, but trades them for a bigger editorial miss (the shooting) and weaker P1/P5 coverage. It does not improve the exported clips overall. The next fix should target the 525–630s miss: windows with garbled/noisy transcript should not score to zero when audio is active and surrounding context is the climax. That fix, like the others, needs a regression test and a fresh real-video check before it is claimed.

The two implementations remain divergent and are preserved for comparison. No code from the local-only commits has been pushed by this update, and no merge has been attempted.

## New work — source discovery and TikTok tracking (branch `feat/vidclip-3-discover-track`)

These features are on branch `feat/vidclip-3-discover-track`, branched from
`feat/vidclip-3-exit-loop` at `120632e`. They have NOT been merged or
released, and PR #5 stays draft. They do not change clip selection or
transcript scoring in any way.

### Source discovery (`vidclip_discover.py`, `vidclip.py discover`)

Implements the picker from `how-to-pick-next-clips.md` as code. The user
supplies a candidate list (JSON or CSV: title, source/channel, duration,
hook line, notes, plus 1–5 scores). Each candidate is scored 1–5 on hook
in the first 10 seconds, clear story in 60–90 seconds, visual variety,
stakes/emotion, and searchable name/place — total out of 25, cut only at
18 or more. Candidates are ranked, flagged if already posted (from a
posted list, if supplied), and saved as ranked JSON. The six candidates
from the picker doc are included as seed examples (`--seed`); their scores
are examples consistent with the doc's High/Medium guesses, not measured
values. No scraping of TikTok or YouTube, no API, no login.

### TikTok tracking and gamification (`vidclip_track.py`, `vidclip.py track`)

Records snapshots for @exittheloop (date, followers, total likes,
per-video views/likes/comments) in a local JSON file and computes points,
levels, posting streaks, and badges from those snapshots only.
`track --report` prints the current level, points, badges earned, and
next badge. Seeded with the verified Dec 5, 2026 baseline: 204 followers,
4,397 likes; Chrys Parts 1–3 at 26/32/29 views, Sauce Walka Parts 1–4 at
39/43/50/37 views (all 0 likes/comments), Tommy G drone at 1,114 views,
16 likes.

**Limitation, stated honestly:** VidClip does not fetch live TikTok data.
TikTok offers no official personal-account stats API usable here, and the
Dec 5, 2026 live check hit a login prompt. Snapshots must be entered by
hand, from a stats file, or from CLI arguments (the dashboard / cron
re-check supplies them). Any points, levels, or badges are only as
current as the last recorded snapshot.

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

The Dec 5, 2026 real-video audit of the local-only integrated remote line (`cc18e9c`) does not change this decision: it passes evidence-window validation (34/34 cues inside) but misses the 525–630s shooting sequence, weakens P1/P5 coverage, and its titles are not ready for publication. Passing evidence-window validation does not establish editorial quality.

## Rights, safety and editorial standards

VidClip is an editing and analysis tool, not a source of republication rights. Users must have permission to use the footage. Allegations must not be presented as convictions; names, dates, locations and legal outcomes require verification. The tool must not fabricate details to fill narration or metadata.
