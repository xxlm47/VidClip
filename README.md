# VidClip

**Offline-first video highlight finder and clip exporter, designed for Android.**

VidClip turns a long video you have permission to use into a shortlist of shorter moments. The first release is deliberately lightweight: Python standard library + FFmpeg/FFprobe. No AI account, paid API, database server, or local model is required.

> **Status: VidClip 3.0 development branch.** The core remains an offline-first MVP; milestone work is being delivered incrementally and not every planned feature is implemented yet. The baseline detector uses audio activity and silence boundaries. It does not understand speech meaning, detect jokes, verify story completeness, or predict views. Scores are technical ranking signals, not viral predictions.

## Why VidClip

- Android + Termux, including low-memory devices.
- Offline fallback with no AI quota or billing dependency.
- Transparent scoring: explain why a segment ranked highly and what the detector cannot know.
- Defaults to **up to 6 clips**, each **90–120 seconds**, with a hard minimum of **60 seconds** and subtitles disabled. Fewer than six are returned when the source does not contain enough qualifying material. VidClip refuses to pad the quota with clips shorter than the requested minimum.
- Local files stay local. No upload, telemetry, or account required by the core.
- Optional transcription and semantic ranking can be added as separate providers later.

## MVP features

- Probe video metadata with FFprobe.
- Detect active-audio regions and silence boundaries with FFmpeg when audio exists.
- Accept silent video sources using explicitly unscored video-only candidate windows.
- Generate candidate windows from the configured minimum (90 seconds by default) up to 120 seconds.
- Rank candidates using speech/activity density and duration.
- Select configurable non-overlapping clips.
- Export MP4 (H.264 + AAC) in source aspect ratio or center-cropped 9:16.
- Save JSON and CSV reports with timestamps, scores, and detector limitations.
- Generate a TikTok title, up to five relevant hashtags, and a copy-ready caption for every clip; save `titles_and_hashtags.txt` and `clip_metadata.json`.
- Keep the original video unchanged.

## Requirements

- Python 3.9+ (standard library only)
- FFmpeg and FFprobe on PATH
- Termux storage permission if importing from shared Android storage

## Android / Termux quick start

```bash
pkg update -y
pkg install -y python ffmpeg git
termux-setup-storage
git clone https://github.com/xxlm47/VidClip.git
cd VidClip
```

Analyze a downloaded video (replace the example path):

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4
```

Default run: export up to six clips, each 90–120 seconds, without subtitles:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4
```

Override the defaults when needed:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --clips 6 --min-duration 90 --max-duration 120 --subtitle-mode none
```

The source must contain enough footage for the requested non-overlapping clips. The default is up to six clips. Every exported clip must be at least 60 seconds; the default target is 90–120 seconds. If fewer than six moments qualify, VidClip exports fewer rather than creating short or padded filler clips.

Create vertical clips:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --aspect vertical
```

Choose a shorter ceiling:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --max-duration 60 --clips 5
```

Outputs are written under a unique timestamped folder inside `output/<video-name>/` by default, so a new run does not overwrite earlier clips. VidClip also copies completed exports to Android shared storage at `Movies/VidClip/<video-name>/<run-id>/` when `termux-setup-storage` permission is available. Open the Android Files app and browse to **Internal storage → Movies → VidClip**. Use `--output /path/to/empty-folder` to choose another location; VidClip refuses to overwrite a non-empty custom output folder.

Run the lightweight unit tests (no video fixture or AI model required):

```bash
python -m unittest discover -s tests -v
```

## TikTok titles, hashtags, and captions

Every run creates `titles_and_hashtags.txt` and `clip_metadata.json` alongside the MP4s. Each clip gets its own title, up to five hashtags, and a copy-ready caption. These files are also copied into Android shared storage with the videos.

For accurate clip-specific wording, provide a timed transcript while keeping subtitles disabled:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --transcript ~/storage/shared/Download/your-video.srt
```

Or, if whisper.cpp is already installed with a local model, let VidClip transcribe locally:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --whisper-model /path/to/ggml-model.bin
```

Neither option burns subtitles into the MP4 when the default `--subtitle-mode none` is used. Without a transcript, VidClip creates clearly marked filename-based draft titles and tags; it does not pretend to understand the clip's spoken content. Always review names, context, and hashtags before posting. This metadata generator is offline and does not require an API key.

## How the baseline works

1. FFprobe reads duration, dimensions, and stream information.
2. When audio exists, FFmpeg's `silencedetect` filter finds quiet intervals.
3. VidClip converts the remaining active intervals into candidate windows. For silent sources, it generates unscored video-only windows instead.
4. Candidates are scored using active-audio coverage and usable duration.
5. Greedy overlap suppression keeps the best distinct moments.
6. FFmpeg exports each selected range and a machine-readable report.

**Important limitation:** audio activity is only a proxy. A loud moment is not necessarily interesting, and a quiet explanation may be excellent. This version does not transcribe words or understand context. The report labels its score as a baseline technical score, not a viral score.

## Story-aware mode (optional, no AI required)

If you already have a timed subtitle file, pass it with `--transcript`:

```bash
python vidclip.py analyze video.mp4 --transcript video.srt --clips 5 --max-duration 120
```

VidClip parses timed SRT/WebVTT cues and adds separate transcript evidence for opening-hook wording, story-transition and payoff phrases, transcript coverage, word density, punctuation, and limited lexical signals. It also reports short transcript excerpts and an uncertainty note for each candidate. Story setup/transition/payoff checks are heuristics—not semantic understanding, verified story completeness, emotion detection, or viral predictions. Similar transcript segments can be suppressed even when they occur at different timestamps. The JSON report keeps technical and transcript scores separate. Without a sidecar or user-supplied local whisper.cpp model, the offline audio-only workflow still works.

Every exported clip is checked for readable media, duration, video stream, and expected audio stream. Invalid exports stop the run with a clear error.

See [docs/VIDEO-ANALYSIS-PIPELINE.md](docs/VIDEO-ANALYSIS-PIPELINE.md) and [docs/SAMPLE-VIDEO-ANALYSIS.md](docs/SAMPLE-VIDEO-ANALYSIS.md).

## VidClip 3.0 development roadmap\n\nSee [docs/VIDCLIP-3-ROADMAP.md](docs/VIDCLIP-3-ROADMAP.md) for milestone status, remaining work, and release gates.\n\n## Planned upgrades

- [x] Optional local Whisper.cpp transcription and per-clip caption export.
- [x] Extract embedded text subtitle tracks; image-based subtitle tracks still need conversion or transcription.
- [x] Silent-video input support with honest zero-score reporting.
- [ ] Stronger semantic highlight ranking: hook, payoff, story completeness, useful information, context.
- [x] Optional scene-change timestamps as independent evidence (not semantic meaning).\n- [ ] Motion signals as independent, explainable score components.
- [ ] Caption generation and editable subtitle files.
- [ ] Safer vertical reframing; speaker/subject tracking as an optional heavier feature.
- [ ] Local browser review dashboard and Android-friendly import workflow.
- [ ] Trend Radar with dated sources, niche filters, and freshness labels.
- [ ] User feedback loop that learns which selected clips perform well.
- [x] Lightweight unit tests for candidate selection, active-audio scoring, and MP4 filename handling.
- [ ] End-to-end tests with a small licensed/public-domain video fixture.

## Design principles

- **No mandatory AI:** core analysis and export must still work when every AI provider is unavailable.
- **No surprise costs:** no paid fallback, metered service, or billing path.
- **No destructive edits:** source media is never overwritten.
- **Explain uncertainty:** distinguish measured signals from semantic judgments.
- **Human approval:** exports are created locally; publishing remains user-controlled.
- **Rights-aware:** only process and republish footage you own or are licensed/authorized to use. Downloading a video does not grant republication rights. No DRM circumvention.

## Competitor research

See [docs/COMPETITOR-RESEARCH.md](docs/COMPETITOR-RESEARCH.md) for the comparison of AutoClip and VideoHighlighter and the design decisions VidClip adopts.

## License

MIT. See [LICENSE](LICENSE).
