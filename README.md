# VidClip

**Offline-first video highlight finder and clip exporter, designed for Android.**

VidClip turns a long video you have permission to use into a shortlist of shorter moments. The first release is deliberately lightweight: Python standard library + FFmpeg/FFprobe. No AI account, paid API, database server, or local model is required.

> **Status: VidClip 3.0 development branch — not release-ready.** The tool has a 60-second hard minimum, a 90–120-second default target and a maximum of six clips. Transcript-backed ranking uses transparent lexical heuristics, not semantic understanding. A supplied real-video run passed duration/codec checks, but review found missed story context, an out-of-window evidence timestamp, weak publishing metadata and landscape output. Android/Termux validation remains outstanding. See [the release roadmap](docs/VIDCLIP-3-ROADMAP.md).

## Why VidClip

- Android + Termux, including low-memory devices.
- Offline fallback with no AI quota or billing dependency.
- Transparent scoring: explain why a segment ranked highly and what the detector cannot know.
- Defaults to **up to 6 clips**, each **90–120 seconds**, with a hard minimum of **60 seconds** and subtitles disabled. Fewer than six are returned when the source does not contain enough qualifying material.
- Local files stay local. No upload, telemetry, or account required by the core.
- No claim that scores predict audience interest or virality.

## MVP features

- Probe video metadata with FFprobe.
- Detect active-audio regions and silence boundaries with FFmpeg when audio exists.
- Accept silent video sources using explicitly unscored video-only candidate windows.
- Generate candidate windows from the configured minimum (90 seconds by default) up to 120 seconds.
- Rank candidates using technical audio/activity signals and optional transcript heuristics.
- Select configurable non-overlapping clips.
- Export MP4 (H.264 + AAC) in source aspect ratio or center-cropped 9:16.
- Save JSON and CSV reports with timestamps, scores, and detector limitations.
- Generate draft titles, hashtags and captions in `titles_and_hashtags.txt` and `clip_metadata.json`. **Review these before publishing:** current validation found truncated/garbled titles and weak tags.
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

Default run: export up to six clips, each 90–120 seconds, without generated subtitles:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4
```

Override the defaults when needed:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --clips 6 --min-duration 90 --max-duration 120 --subtitle-mode none
```

Every exported clip must be at least 60 seconds; the default target is 90–120 seconds. If fewer than six moments qualify, VidClip exports fewer rather than creating filler clips.

Create vertical clips (currently a center-crop option, not subject-aware reframing):

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --aspect vertical
```

Outputs are written under a unique timestamped folder inside `output/<video-name>/` by default, so a new run does not overwrite earlier clips. VidClip also copies completed exports to Android shared storage at `Movies/VidClip/<video-name>/<run-id>/` when `termux-setup-storage` permission is available. Open the Android Files app and browse to **Internal storage → Movies → VidClip**. Use `--output /path/to/empty-folder` to choose another location; VidClip refuses to overwrite a non-empty custom output folder.

Run the lightweight unit tests:

```bash
python -m unittest discover -s tests -v
```

## TikTok titles, hashtags, and captions

Every run creates `titles_and_hashtags.txt` and `clip_metadata.json` alongside the MP4s. These are **drafts, not verified publishing copy**. The supplied real-video test exposed truncated titles, garbled transcript wording and weak/unrelated hashtags. Do not publish without checking each title and tag against the actual clip.

For clip-specific transcript evidence, provide a timed transcript while keeping generated subtitles disabled:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --transcript ~/storage/shared/Download/your-video.srt
```

Or, if whisper.cpp is already installed with a local model, let VidClip transcribe locally:

```bash
python vidclip.py analyze ~/storage/shared/Download/your-video.mp4 --whisper-model /path/to/ggml-model.bin
```

Neither option burns generated subtitles into the MP4 when the default `--subtitle-mode none` is used. Disabling generated subtitles does not remove text already burned into the source footage.

## Story-aware mode (optional, no AI required)

VidClip parses timed SRT/WebVTT cues and adds separate transcript evidence for opening-hook wording, story-transition and payoff phrases, transcript coverage, word density, punctuation and limited lexical signals. It reports transcript excerpts and uncertainty notes. These are heuristics—not semantic understanding, verified story completeness, emotion detection or virality predictions. Similar transcript segments can be suppressed even when they occur at different timestamps.

A supplied real-video comparison showed that story relevance still needs improvement: a major 448–495-second segment was missed, the opening 0–45 seconds was omitted, and one evidence timestamp was outside its exported clip. These are tracked as release blockers in the roadmap.

Every exported clip is checked with FFprobe for readable media, duration, video stream and expected audio stream. This does not replace full playback or editorial review.

See [docs/VIDEO-ANALYSIS-PIPELINE.md](docs/VIDEO-ANALYSIS-PIPELINE.md), [docs/SAMPLE-VIDEO-ANALYSIS.md](docs/SAMPLE-VIDEO-ANALYSIS.md), and [docs/VIDCLIP-3-ROADMAP.md](docs/VIDCLIP-3-ROADMAP.md).

## Design principles

- **No mandatory AI:** core analysis and export must work without paid APIs.
- **No surprise costs:** no paid fallback, metered service or billing path.
- **No destructive edits:** source media is never overwritten.
- **Explain uncertainty:** distinguish measured signals from heuristics and human review.
- **Human approval:** exports are created locally; publishing remains user-controlled.
- **Rights-aware:** only process and republish footage you own or are licensed/authorized to use.

## License

MIT. See [LICENSE](LICENSE).
