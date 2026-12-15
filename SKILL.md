---
name: suiteschat-tutorial-video
description: Builds a polished 60fps vertical (1080x1920) SuitesChat feature tutorial video from iOS Simulator recordings driven by Maestro, with ElevenLabs voice-over, word-by-word karaoke subtitles, zoom camera, tap dots, field highlights, red logo-reveal intro, music/SFX and the app's splash outro, rendered with HyperFrames. Use when asked to make a tutorial, how-to, walkthrough or demo video of an app feature ("bikin video tutorial", "video cara pakai fitur ...") in the same style as the "reply with /" Reply Templates video.
---

# SuitesChat tutorial video

> **Ask the opening style first (optional): problem or direct.**
> - **Problem opening:** conversation list + red "THE PROBLEM" caption. Example video `docs/preview.mp4` (opening: `docs/preview-problem-opening.gif`).
> - **Direct opening (default):** the real app screen with a `NEW` caption and "Meet the new <feature>.", no problem beat. Example video `docs/preview-direct.mp4` (opening: `docs/preview-direct-opening.gif`), files in `templates/examples/widget-direct/`.
> Details in step 1 and reference.md "Opening styles".

Reference result: the "how to reply with `/`" video. Everything it uses is bundled here, and the pipeline was verified to regenerate that video's timeline and `index.html` byte-for-byte.

**What a new video needs from the user:** the feature + the steps to show, and a simulator that is booted, logged in, with the app installed and the right demo data. Also ask once whether to open with a problem (see "Opening style" in step 1). Everything else is automated below.

## Prerequisites (check first, tell the user what is missing)

- macOS + Xcode Simulator with the app installed, booted, logged in, demo data seeded (the reference video needs a conversation "Sarah Mitchell" with two customer messages).
- CLI: `maestro` (`~/.maestro/bin`), `ffmpeg`/`ffprobe`, `node` 22.19+ (npx), `python3` + Pillow. Network is needed (GSAP/Lottie CDN, `npx hyperframes@0.10.43`).
- ElevenLabs MCP namespace `plugin-elevenlabs-elevenlabs` connected (voice-over). Never paste or log API keys.
- Simulator UDID: `xcrun simctl list devices booted`.

## Workflow

Copy this checklist and track it:

```
- [ ] 1 Plan steps + opening style (problem or direct) -> Maestro flow(s) with marks, narration lines
- [ ] 2 init workdir
- [ ] 3 Record + convert to CFR
- [ ] 4 Voice-over (+ word timings)
- [ ] 5 Map recording times -> segments.json
- [ ] 6 Edit gen.py content (captions, taps, highlights, cards)
- [ ] 7 build_all + visual check
- [ ] 8 Render 60fps + verify
```

Always work in a work dir, never edit the skill's own scripts for one video:

```bash
SK=~/.cursor/skills/suiteschat-tutorial-video          # wherever this skill is installed (see README.md)
export TUTORIAL_WORK=/tmp/suiteschat-tutorial-<slug>
$SK/scripts/init_workdir.sh $TUTORIAL_WORK            # copies editable scripts, templates, assets, hf/ project
```

### 1. Plan
Write the user-visible steps (one sentence each). Write `$TUTORIAL_WORK/flows/main.yaml` from `templates/flows/main.yaml`: use text selectors from the app UI, and put `- evalScript: ${http.get('http://127.0.0.1:8765/mark?n=NAME')}` right before/after each step; the marks give wall-clock times for step 5. Keep a `prelaunch.yaml` (restart app to the home list) and a `clear.yaml` if the flow is split in two recordings (UI state resets between parts).

Write `narration.json` (`voice_id` `FGr8QGkaG37Ub1YI8tEG`, `eleven_multilingual_v2`). Short English lines, one per step. Line schema in [reference.md](reference.md). Cut each source window to the action so the voice is not sitting on a still.

**Opening style (ask the user, it is optional).** Use `AskQuestion` once: "Open with a problem beat, or go direct?"
- **Problem opening** (the Reply Templates video): after the logo intro, the conversation list with rows flying in and a red "THE PROBLEM" caption, then the steps. Pick it when the feature fixes a pain people recognise (typing the same reply again and again). The user then supplies the problem sentence.
- **Direct opening** (the widget video `widget-tutorial-60fps-v9.mp4`, example in `templates/examples/widget-direct/`): logo intro, then the real app screen with a `NEW` caption and a first narration line "Meet the new <feature>." on the `home` segment, no problem beat. Then the steps on the real screen, a live result demo, a result end card, and the logo fly-in outro. Default to this when the user does not choose, or when the feature is a new capability whose result is visible on screen.
If the user wants a direct opening, do not write a problem line or `freeze_card`/problem-list segments; start `GROUPS` with `('home', None, 'NEW', BLUE, 'Meet the new <feature>', ...)`. Details: reference.md "Opening styles".

### 3. Record
```bash
xcrun simctl list devices booted                       # UDID
$SK/scripts/record.sh <UDID> $TUTORIAL_WORK/flows/main.yaml $TUTORIAL_WORK/recordings/raw.mp4 $TUTORIAL_WORK/flows/prelaunch.yaml
$SK/scripts/to_cfr.sh $TUTORIAL_WORK/recordings/raw.mp4 $TUTORIAL_WORK/part1_cfr.mp4   # CFR 30fps, required
```
Recordings referenced in `segments.json` must sit directly in `$TUTORIAL_WORK` (e.g. `part1_cfr.mp4`). Watch the result as frames (`ffmpeg -vf fps=1,scale=300:-1,tile=...` contact sheet); re-record if a tap missed.

### 4. Voice-over
For each narration line call `creative_generate_speech` (voice above) once, then `creative_get_generations` and `curl -sfL -o $TUTORIAL_WORK/vo/<id>.mp3 <full_res_url>`. Do not poll in a loop, do not re-run a line to "retry" (it bills again). Then:
```bash
$SK/scripts/transcribe_all.sh          # -> vo/words/<id>.json (word timings)
```

### 5. segments.json
List of `[label, src, t0, t1, speed, pre]` (see reference.md). Source times: mark timestamp minus `rec_started` in `marks.log`, then calibrate against real frames (tap reaction frame) and cut long typing at 2.5-3x. Add freeze segments (`src: null`) where narration needs more time than the recording gives; `build_master.py` extends segments automatically so each VO line fits. `logo_open` (3.4 s) must stay first, `freeze_card` is the "Meet ..." title card.

### 6. gen.py content (edit the work copy)
Only the content section changes: `GROUPS` (kicker, caption, camera focus/zoom, highlight rect per step), `TAPS` (recording, screen-reaction time, x/y normalised to the phone screen), `TYPING` (search windows for keyboard ticks; the ticks themselves follow frames where text appears, and taps get tap sounds automatically), `PUSH` (per-field zoom), explainer card (`xa`), intro card and end card text, subtitle/VO ids. Everything else (camera, taps, intro, audio, subtitles, splash) is the shared design system; do not restyle it without being asked. Measure highlight rects on a still frame (`ffmpeg -ss T -i master.mp4 -frames:v 1`), values are fractions of the phone screen.

### 7. Build and check
```bash
$SK/scripts/build_all.sh               # master.mp4 + timeline.json -> cut-outs -> hf/index.html -> hyperframes check (0 errors)
cd $TUTORIAL_WORK/hf && npx --yes hyperframes@0.10.43 snapshot --at 4,12,30,60,90   # contact sheet; view it
```

Run `AUDIT=1 python3 $TUTORIAL_WORK/gen.py` once: every step must say `OK` (phone top edge below the caption band, phone bottom at 1740 or lower, no hollow strips beside the phone; the script positions the camera automatically). Caption top/left padding follow the logo, do not move them. Check each highlight sits on the right element, captions match the voice, no overlapping tweens. If segments, narration or timings change, re-run `build_all.sh` (it re-copies a fresh master; a stale `hf/assets/master.mp4` once shifted every highlight).

Quality checks before the final render (both are common failures):
- **Highlights:** every spot rect must hug its element (PAD 14). Verify on a snapshot at the time each highlight is visible; if the rect is off by more than a few px, re-measure on the frame, do not guess.
- **Dead air:** no stretch longer than about 2 s on one screen (3 to 4 s feels uncomfortable to watch; this is the most common failure of weaker models) with no tap/typing/camera move and no voice-over. On the contact sheet, look for consecutive near-identical frames; fix by trimming or speeding up the segment (`speed` field), cutting the idle part, or adding a short narration line or a highlight/camera move.

### 8. Render
Renders take about 5 minutes: run `$SK/scripts/render.sh <name>` with `block_until_ms: 0`, then wait on it. Verify with the ffprobe line it prints (h264 60 fps + aac, expected duration) and tell the user the path in `$TUTORIAL_WORK/out/`. Copy the final mp4 where the user wants it (default `~/Movies/<slug>/`). Version names `v1`, `v2` per iteration.

## One-prompt example for teammates

> Use the `suiteschat-tutorial-video` skill. Make a tutorial video for **<feature>** in the same style as the Reply Templates video. Steps: 1) ... 2) ... 3) ... Simulator: iPhone 17 Pro booted and logged in, test data: <contact/etc>. Output: 60fps to `~/Movies/<name>/`.

## Limits (say so honestly)

- "Same style" = same design system, intro/outro, audio and camera behaviour. Content (steps, selectors, highlight rects, copy) is always per video, so the agent rewrites the content section; it is not a template where only text is swapped.
- Needs an iOS Simulator run; Android recordings would need a different `record.sh` and different phone box/bezel constants.
- The app UI strings in `templates/flows/*.yaml` are for the Reply Templates screens; new features need new selectors.
- The notification SFX is an original lookalike, not WhatsApp's copyrighted tone.

## More detail

- File formats, timing rules, constants, approved style decisions and known pitfalls: [reference.md](reference.md)
- Reference inputs: `templates/segments.example.json`, `templates/narration.example.json`, `templates/patches.example.json`, `templates/flows/`
- Custom branding from PNGs only: when the user gives a folder (or files) with `logo.png` [+ `wordmark.png`, `color.txt`, `outro.json`], run `python3 $SK/scripts/make_brand_assets.py --brand-dir <dir> [--color '#RRGGBB']` right after `init_workdir.sh` (a base colour given in the prompt goes into `--color`, else `color.txt`, else it is auto-detected; if the logo was only attached in chat and you cannot get a file path, save it as `<dir>/logo.png` or ask for the path; it must be a transparent PNG; without `outro.json` the outro is colour flood + logo lockup). Verify with snapshots at 0.3-3.6 s and near the end before rendering. Details: README "Customizing the intro".
- Bundled brand/audio assets: `assets/` (red mark, lockups, `bgm.mp3`, `sfx_logo.mp3`, `sfx_whoosh.mp3`, `sfx_fly.mp3`, `sfx_notif.mp3`, `sfx_tap.mp3`, `suiteschat-splash.json`)
