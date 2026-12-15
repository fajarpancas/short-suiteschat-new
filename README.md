# suiteschat-tutorial-video

> ## Choose the opening first: problem or direct
>
> The agent asks this once before planning (it is optional). Both styles share the same logo intro, camera, audio and outro.
>
> | | **Problem opening** | **Direct opening** (default) |
> |---|---|---|
> | Starts with | conversation list, rows flying in, red "THE PROBLEM" caption | the real app screen with a `NEW` caption and "Meet the new <feature>." |
> | You provide | a one or two sentence problem | nothing extra |
> | Use when | the feature fixes a pain people recognise | the feature is new and its result is visible on screen |
> | First 10 s | [![Problem opening](docs/preview-problem-opening.gif)](docs/preview.mp4) | [![Direct opening](docs/preview-direct-opening.gif)](docs/preview-direct.mp4) |
> | Full video | [`docs/preview.mp4`](docs/preview.mp4) (Reply Templates, 98 s) | [`docs/preview-direct.mp4`](docs/preview-direct.mp4) (Home Screen widget, 60 s) |
>
> Direct opening example files and recipe: [`templates/examples/widget-direct/`](templates/examples/widget-direct/NOTES.md), [reference.md "Opening styles"](reference.md).

> ### Sample prompts (copy, edit the `<...>`, send in a Cursor Agent chat)
>
> **Direct opening** (default, shortest; no problem sentence needed):
>
> ```
> Use the suiteschat-tutorial-video skill. Read SKILL.md and reference.md, then do the whole flow to a finished mp4.
> Feature: "Home Screen widget". Opening style: direct (open on "Meet the Home Screen widget.", no problem beat).
> Steps: 1) long-press the Home Screen wallpaper 2) tap Edit, then "Add Widget" 3) search "SuitesChat", pick the medium size
> 4) tap "Add Widget", then Done 5) background the app and show new messages arriving on the widget 6) tap a row to open that chat.
> Simulator: <iPhone 18 Pro>, UDID <UDID>, Booted, app logged in with demo data. Bundle id: <ai.ninjasuites.suiteschat.app>.
> Voice: ElevenLabs FGr8QGkaG37Ub1YI8tEG, eleven_multilingual_v2, English, one short sentence per step.
> Output: ~/Movies/<name>/<name>-60fps-v1.mp4. Show a contact sheet before the final render. Do not commit or push.
> ```
>
> **Problem opening** (adds one problem sentence; the video starts on the red "THE PROBLEM" caption):
>
> ```
> Use the suiteschat-tutorial-video skill. Read SKILL.md and reference.md, then do the whole flow to a finished mp4.
> Feature: "Reply Templates (reply with /)". Opening style: problem.
> Problem: customers keep asking the same thing ("Is my payment still pending?") and staff type the same reply again and again.
> Steps: 1) Account tab 2) Saved Replies 3) Add reply template 4) fill title, description, short code "payment" 5) tap Submit
> 6) open chat "Sarah Mitchell", type "/pay", tap "/payment", tap send.
> Simulator, voice and output: same as above.
> ```
>
> Full templates (branding, rules, revision prompts): [Part B3](#b3-give-the-command-to-the-agent).

> ## Key tools (click to open each landing page)
>
> | Tool | What it does here |
> |---|---|
> | [**Cursor**](https://cursor.com) | the AI agent that runs this skill from start to finish. Recommended model: **Claude Opus / Sonnet** (see [A6](#a6-which-ai-model-can-i-use)) |
> | [**Maestro**](https://maestro.dev) ([docs](https://docs.maestro.dev)) | taps and types in the iOS Simulator by script, so every take is repeatable |
> | [**ElevenLabs**](https://elevenlabs.io) ([docs](https://elevenlabs.io/docs)) | voice-over, sound effects and background music, through its MCP plugin in Cursor |
> | [**HyperFrames**](https://hyperframes.heygen.com) ([GitHub](https://github.com/heygen-com/hyperframes)) | turns the HTML composition into the final 60 fps mp4 |
> | [**GSAP**](https://gsap.com) | the animation engine behind camera moves, captions and highlights |
> | [**ffmpeg**](https://ffmpeg.org) | recording conversion, cuts, audio mix and verification (`ffprobe`) |
> | [**Xcode**](https://developer.apple.com/xcode/) Simulator | the iPhone Pro simulator that gets recorded |
> | [**Node.js**](https://nodejs.org) 22.19+, [**Homebrew**](https://brew.sh), [**Pillow**](https://python-pillow.org), [**Java 17+**](https://adoptium.net) | prerequisites for HyperFrames, installs, image tools and Maestro |

An agent skill ([Cursor](https://cursor.com)) that automatically produces a **SuitesChat feature tutorial video**, in the same style as the "how to reply with `/`" video (Reply Templates):

- 60fps, vertical 1080x1920, any length (the video is as long as its steps and narration need)
- iOS Simulator screen recording driven automatically by [Maestro](https://maestro.dev) (taps and typing are done by script, not by hand)
- [ElevenLabs](https://elevenlabs.io) voice-over + word-by-word karaoke subtitles
- Automatic zoom camera, Android-style tap dots, highlights on the element being explained
- A soft sound on every tap and keyboard ticks while typing
- One consistent red background, and every text outside the app (captions, subtitles, cards) in **Inter**, the same font as the app
- Red logo intro (comet falls, flash, logo flies to the top right), upbeat funk-pop background music ([ElevenLabs](https://elevenlabs.io) Music) + SFX, and an outro where the logo flies from the top right back to the centre and the wordmark opens

The video is built with [HyperFrames](https://hyperframes.heygen.com) (HTML + [GSAP](https://gsap.com), rendered to mp4). The result is an mp4 in the working folder's `out/`.

## What stays the same, what changes

> Important: what stays exactly the same is the **style** (intro, camera, subtitles, audio, outro). The content of the video (steps, button selectors, highlight positions, text) is different for every feature, so the agent rewrites that part. This skill is not a template where you only swap the text.

---

## Part A. One-time setup (per laptop)

It is assumed you are a developer and already have [Xcode](https://developer.apple.com/xcode/), a simulator and [Node.js](https://nodejs.org), and can run the SuitesChat app in the simulator. What to make sure of specifically for this skill:

### A1. Simulator and app ready to record

1. A **Pro-series iPhone simulator** (17 Pro, 18 Pro, etc.), because the recording is **1206x2622 px** and every layout number in this skill is calculated for that size. Other devices shift the layout (the numbers in `gen.py` and `mkcut.py` would have to be adjusted).
2. Simulator is **Booted**, the SuitesChat app is installed and running, in English (Maestro selectors use English button text, e.g. "Account", "Saved Replies"). Note its UDID:
   ```bash
   xcrun simctl list devices booted
   ```
3. **Bundle id**: the bundled Maestro flows use `appId: ai.ninjasuites.suiteschat.app` (production build). If the build you run is different (staging, dev), change `appId` in every `flows/*.yaml` in the working folder. Check the installed id:
   ```bash
   xcrun simctl listapps booted | grep -i CFBundleIdentifier
   ```
4. Turn off anything that disturbs the recording: system notifications, and in the Simulator menu, I/O, Keyboard, untick "Connect Hardware Keyboard" so the on-screen keyboard appears as in the video.

### A2. Login and demo data

Use **demo data** (dummy data you prepare on purpose), not real customer data. Why:

- **Tidy and on-topic.** The video should show exactly what the feature needs and nothing else. With demo data you decide what appears on screen: a clean Conversations list, a short and clear incoming message, sensible names. Real accounts are usually messy (long chat history, random names, unrelated unread badges), which distracts from the feature being explained.
- **Repeatable.** The Maestro flow taps and types fixed text and expects fixed contacts and messages. If the data is always the same, a re-record (after a missed tap, or for a revision) looks identical to the previous take, so the video stays consistent between versions.
- **Privacy and safety.** Everything on screen ends up in a video that may be shared publicly: names, phone numbers, message content. Real customer data must never appear in it, and sending messages in the recording should never reach a real customer.

1. Log in with a demo staff account and keep the session logged in.
2. For the reference video (Reply Templates): a demo conversation with the contact **Sarah Mitchell** (demo number) and two incoming messages:
   1. `Hi, I paid invoice #INV-2041 two days ago but my payment status still shows Pending.`
   2. `Money already left my bank account. Can you please check?`

   Plus a few other demo contacts so the Conversations list looks full (the reference uses about 7 conversations).
3. For other features, prepare demo data that matches the steps being recorded. Use fictional names.
4. Leave the app on the Conversations screen.

### A3. Command line tools

Make sure everything is there (install with [Homebrew](https://brew.sh) if not):

| Tool | Check | Notes |
|---|---|---|
| [ffmpeg](https://ffmpeg.org) and ffprobe | `ffmpeg -version` | `brew install ffmpeg` |
| [Node.js](https://nodejs.org) 22.19+ | `node -v` | HyperFrames refuses to run on older Node; `npx` downloads it automatically |
| Python 3 + [Pillow](https://python-pillow.org) | `python3 -c "import PIL"` | `pip3 install Pillow` |
| [Maestro](https://maestro.dev) | `maestro --version` | `curl -fsSL "https://get.maestro.mobile.dev" \| bash`, add `~/.maestro/bin` to PATH; needs [Java 17+](https://adoptium.net) |

### A4. [ElevenLabs](https://elevenlabs.io) in Cursor (voice-over and SFX)

1. An ElevenLabs account with credits (one reference video is about 20 narration lines).
2. Install and log in to the **ElevenLabs** MCP/plugin in Cursor (Settings, Tools and MCP). Check by asking the agent to list the ElevenLabs tools; `creative_generate_speech` must be there.
3. Never put the API key in the repo or in chat.

Voice used: `FGr8QGkaG37Ub1YI8tEG`, model `eleven_multilingual_v2` (already in `narration.example.json`).

### A5. Install this skill

```bash
git clone https://github.com/fajarpancas/short-suiteschat-new.git ~/.cursor/skills/suiteschat-tutorial-video
```

Or per project: clone into `<project>/.cursor/skills/suiteschat-tutorial-video`.

Update the skill to the latest version (run any time):
```bash
git -C ~/.cursor/skills/suiteschat-tutorial-video pull
```

After cloning or pulling, open a new Cursor chat so the skill is picked up.

### A6. Which AI model can I use?

**Recommended: Claude Opus** for long or complex videos (many taps, callouts, several spliced takes) and **Claude Sonnet** for short videos (3 or 4 steps). This skill was built and tested with Claude.

**Not recommended: Grok.** A test run with Grok left many gaps:
- **Highlights miss the element** (the rectangle does not hug the button or field being explained).
- **Dead air:** stretches of 3 to 4 seconds on one screen with no action and no voice-over, which is uncomfortable to watch.

Other models (GPT, Gemini, and so on) are untested; try a short video first and review it carefully. Nothing in the skill is tied to one model: the instructions are plain text and the hard parts live in deterministic scripts, but the content part (highlight positions, segment timing) needs a careful model.

What the model needs:

1. **Reliable tool use**: run shell commands, read and edit files, and wait for long-running commands (the render takes about 5 minutes).
2. **Access to the ElevenLabs MCP** (see A4): voice-over and SFX are generated through it, so the model must call those tools correctly.
3. **Image understanding**: the agent checks frame snapshots and contact sheets to verify highlights and captions. Without vision you have to check those frames yourself.
4. **Care with numbers and coordinates**: writing `segments.json` and the content part of `gen.py` (highlight positions, tap timing) is the most delicate part. A less careful model tends to be slightly off here, and you will see it when reviewing the video.
5. **A large enough context window**: the flow is long and touches many files.

If a model keeps missing highlights or timing, switch to Claude for that step and ask for a revision (see B5).

---

## Part B. Every time you make a new video

### B1. Decide what the video contains

Prepare a short write-up containing:

- The feature name and the goal of the video (e.g. "How to create and use Reply Templates").
- The list of steps to show, in order, one sentence per step (3 to 10 steps works best).
- The text typed in each step (title, message, etc.) and the button names in the app exactly as they appear on screen.
- The contact or demo data used.
- The output folder, e.g. `~/Movies/video-name/`.

### B2. Check the starting state

- Simulator Booted and the app logged in, on the first screen (Conversations).
- No permission, update or tutorial pop-ups showing in the app.
- Demo data exists (see A2).
- Internet connection on. The Mac must not sleep (adjust Energy settings / do not close the laptop) during the roughly 5 minute render.

### B3. Give the command to the agent

Open a Cursor chat (Agent mode) in any folder, copy the **full prompt** below, fill in the `<...>` parts, and send it.

#### Full prompt (template)

```
Use the suiteschat-tutorial-video skill. Read SKILL.md and reference.md from that skill,
then do the whole flow from start to finished mp4 file, without stopping halfway
unless there is something you genuinely cannot decide on your own.

GOAL
Make a tutorial video for the feature "<FEATURE NAME>" for SuitesChat in exactly the same style as
the "Reply Templates" video (red logo intro, zoom camera, tap dots, highlights, word-by-word karaoke
subtitles, ElevenLabs voice-over, SFX, logo fly-in outro, red background, Inter font). Vertical 1080x1920,
60fps. No fixed length: as long as the steps need.

STEPS TO SHOW (in order)
1) <step 1, button name exactly as on screen>
2) <step 2>
3) <step 3, state the text to type, e.g. title "..." message "...">
... and so on

OPENING STYLE: problem | direct   (direct = no problem sentence, opens on "Meet the new <feature>"; default)
THE PROBLEM AT THE START OF THE VIDEO (only for a problem opening, otherwise delete this section)
<one or two sentences about the problem this feature solves, e.g. "Customers keep
asking the same thing, staff type the same reply again and again">

ENVIRONMENT
- Simulator: <iPhone 18 Pro>, UDID <UDID>, already Booted, app logged in and on the Conversations screen.
- App bundle id: <ai.ninjasuites.suiteschat.app or another>.
- Demo data that already exists: <contacts, incoming messages, etc.>.
- If you need any other data, ask me; do not invent real customer data.

VOICE-OVER
- English, short, one sentence per step.
- ElevenLabs voice FGr8QGkaG37Ub1YI8tEG, model eleven_multilingual_v2.
- Do not regenerate the same line over and over (it burns credits).

BRANDING (optional, delete this section if using the SuitesChat logo and red)
- Brand folder: <~/Desktop/brand containing logo.png, wordmark.png>
- Base color: <#RRGGBB>
(see "Customizing the intro" in the README)

OUTPUT
- Save the render to ~/Movies/<video-name>/ named slash-tutorial-60fps-v1.mp4 (then v2, v3 for revisions).
- After rendering, verify with ffprobe (h264 60fps + aac, duration) and tell me the file path
  plus a summary: duration, number of steps, and what I should check by hand.
- Before the final render, show a contact sheet / frame snapshots so I can check the highlights and captions.

RULES
- Work in the working folder (init_workdir.sh), do not modify the skill's own files.
- Do not commit or push anything.
- Do not use real customer data, names and numbers in the video must be demo data.
- If the recording fails or a tap misses, re-record and tell me.
```

#### Filled-in example (Reply Templates video)

```
Use the suiteschat-tutorial-video skill. Read SKILL.md and reference.md from that skill,
then do the whole flow from start to finished mp4 file, without stopping halfway
unless there is something you genuinely cannot decide on your own.

GOAL
Make a tutorial video for the feature "Reply Templates (reply with /)" for SuitesChat in exactly the
same style as the reference video in the skill. Vertical 1080x1920, 60fps. No fixed
length: as long as the steps need.

STEPS TO SHOW (in order)
1) From Home, tap the "Account" tab
2) Open "Saved Replies"
3) Tap "Add reply template"
4) Fill Title "Payment not updated", Description "Reply when a customer's payment status has not
   updated.", Short code "payment"
5) Fill Message: "Hi " then tap the variable {{contact.first_name}}, continue typing ", thanks for reaching out.
   We're checking your payment now. Status updates can take up to 24 hours, and we'll message you as
   soon as it's confirmed."
6) Tap "Submit"
7) Go back to the "Conversations" tab, open the chat "Sarah Mitchell"
8) Type "/" then "pay", tap the template "/payment", tap the send button

THE PROBLEM AT THE START OF THE VIDEO
Customers keep asking the same thing ("Is my payment still pending?"), and staff type the same
reply again and again.

ENVIRONMENT
- Simulator: iPhone 18 Pro, UDID B728AB13-970F-4EFE-9200-BEB5FF10F060, Booted, already logged in,
  on the Conversations screen.
- App bundle id: ai.ninjasuites.suiteschat.app
- Demo data: contact Sarah Mitchell with two incoming messages about invoice #INV-2041 and a payment
  that is still pending, plus a few other contacts in the list.

VOICE-OVER
- English, short, one sentence per step.
- ElevenLabs voice FGr8QGkaG37Ub1YI8tEG, model eleven_multilingual_v2.
- Do not regenerate the same line over and over.

OUTPUT
- Save the render to ~/Movies/reply-templates/ named slash-tutorial-60fps-v1.mp4.
- After rendering, verify with ffprobe and tell me the file path and a summary.
- Before the final render, show a contact sheet / frame snapshots.

RULES
- Work in the working folder (init_workdir.sh), do not modify the skill's own files.
- Do not commit or push anything.
- Do not use real customer data.
- If the recording fails or a tap misses, re-record and tell me.
```

Tip: the more specific the button text, typed text and demo data, the fewer revisions you need. Revisions are just plain sentences (see B5).

#### Filled-in example (Home Screen widget video, direct opening)

```
Use the suiteschat-tutorial-video skill. Read SKILL.md and reference.md from that skill,
then do the whole flow from start to finished mp4 file, without stopping halfway
unless there is something you genuinely cannot decide on your own.

GOAL
Make a tutorial video for the feature "Home Screen widget" for SuitesChat in exactly the same style as
the reference video. Vertical 1080x1920, 60fps. No fixed length.

OPENING STYLE: direct
Open on the real app screen with a "NEW" caption and "Meet the Home Screen widget." No problem beat.
Reference for this style: templates/examples/widget-direct/ (NOTES.md).

STEPS TO SHOW (in order)
1) Open the in-app guide sheet and go through its tabs (Widget, Gallery, Place), then "Got it"
2) Go to the Home Screen, long-press the wallpaper until the icons jiggle
3) Tap "Edit" > "Add Widget"; search "SuitesChat"
4) Show the Small, Medium and Large sizes, then pick Medium and tap "Add Widget"
5) Place it on the Home Screen and tap Done
6) Background the app: show new messages arriving live on the widget (magnify the widget, banner + sound per message)
7) Tap a row in the widget to open that chat
End card: red background, real widget with rows entering one by one, "Every unread chat. One glance.", CTA "Add it to your Home Screen".

ENVIRONMENT
- Simulator: iPhone 18 Pro, UDID B728AB13-970F-4EFE-9200-BEB5FF10F060, Booted, app (Release, demo data) installed.
- Home Screen must show only demo-safe apps (no other people's apps visible in the wallpaper grid).

VOICE-OVER
- English, one short sentence per step; ElevenLabs FGr8QGkaG37Ub1YI8tEG, eleven_multilingual_v2.

OUTPUT
- ~/Movies/suiteschat-widget-tutorial/widget-tutorial-60fps-v1.mp4; verify with ffprobe; show a contact sheet first.

RULES
- Work in the working folder, do not modify the skill's own files. Do not commit or push. Demo data only.
```

#### Revision prompt (short example)

```
Use the suiteschat-tutorial-video skill, continue from the working folder used before.
Revision: <e.g. the highlight at second 40 is off to the bottom, change the narration of step 5 to "...",
the zoom while explaining the field is too slow>. Rebuild and render as v2 in the same folder.
```

### B4. What the agent does (in order)

You do not need to type any of this, but it helps to know when something gets stuck:

1. **Working folder**: `scripts/init_workdir.sh` creates `/tmp/suiteschat-tutorial-<slug>` containing a copy of the scripts, the assets and the HyperFrames project.
2. **Writes the Maestro flow** and the narration per step.
3. **Records**: `scripts/record.sh` records the simulator while Maestro runs the steps, then `scripts/to_cfr.sh` converts the recording to constant 30fps. The agent checks frames of the recording; if a tap missed, it re-records.
4. **Voice-over**: one mp3 per narration line through ElevenLabs, then `scripts/transcribe_all.sh` gets per-word timing (for the karaoke subtitles).
5. **Timing map**: the agent writes `segments.json` (recording cuts, speed, frame holds) and fits the durations to the length of the voice.
6. **Visual content**: the agent edits the content part of `gen.py` (captions, tap dots, highlight positions, explainer cards).
7. **Build and check**: `scripts/build_all.sh`, then snapshots a few frames to inspect. The agent shows you the result.
8. **Render**: `scripts/render.sh` renders 60fps (about 5 minutes), then checks with `ffprobe`.

### B5. Review and revise

Watch the full video. Revisions can be requested in plain sentences, e.g. "the highlight at 0:40 is off", "the zoom is too slow", "change the 5th narration sentence". Each revision is rendered as a new version (`v2`, `v3`, ...), so older versions are not lost.

---

## Customizing the intro (just provide PNGs)

The intro concept always stays the same: a plain colored background, a comet falls to the center, flash + ring + rays + sparks, the logo appears and the logo text opens to the right and closes again. After that the colored screen **shrinks into a phone screen** (as if the animation had been running inside the phone), the logo flies to the top right and becomes a small icon, the phone screen fades into the app, and the camera zooms in. At the end of the video: a circle in the brand color covers the screen and then the logo appears.

**All you need to prepare are PNG files.** Colors, sizes and positions are calculated automatically.

### How to give the logo to the agent (pick one)

**Way A, recommended: through a folder (most reliable).** Save the PNGs in a folder and write its location in the prompt (example: `~/Desktop/brand`). The agent reads the files straight from disk.

**Way B: attach in the Cursor chat.** Drag and drop `logo.png` (and `wordmark.png`) into the chat box and write in the prompt: "logo attached, save it to the working folder as logo.png". The agent can see attached images but does not always get the original file path. If the agent says it cannot find the file, use Way A. Do not attach screenshots or JPGs: the logo must be a **transparent PNG**, otherwise its white background becomes part of the logo shape.

### Base color (replacing SuitesChat red)

The base color determines: the background of the whole video (intro, steps and cards share one red gradient made from `C_LIGHT`, `C_MAIN`, `C_DARK`) and the glow behind the closing logo. The small logo at the top right is the white symbol. There are three ways to set it, in order of highest priority:

1. **Write it in the prompt**, e.g. `Base color: #0A84FF` (6-digit hex). The agent passes it to the script (`--color '#0A84FF'`).
2. **A `color.txt` file** in the brand folder containing one hex line.
3. **Leave it empty**: the color is detected automatically from the logo (the most dominant saturated color). The result is printed in the terminal and shown in the snapshot; if it is not right, use way 1.

Color tip: pick a color that is dark or saturated enough, because the text and logo on top of it are white (avoid pale yellow or light gray). Do not use black or white as the base color.

### Steps (for anyone making a video)

1. Create a folder, e.g. `~/Desktop/brand`, and fill it with:

   | File | Required? | Contents |
   |---|---|---|
   | `logo.png` | **required** | the logo **symbol** only (no text), **transparent** PNG, ideally 600 px tall or more |
   | `wordmark.png` | optional | the logo **text**, transparent PNG. Without this file the intro shows only the symbol |
   | `color.txt` | optional | one line with the base color, e.g. `#0A84FF`. Can be replaced by writing the color in the prompt |
   | `outro.json` | optional | a Lottie for the closing. Without this file the closing = base-color circle + logo |

2. In the prompt to the agent, mention that folder's location **and the base color** (see the example prompts below). The agent runs:
   ```bash
   python3 ~/.cursor/skills/suiteschat-tutorial-video/scripts/make_brand_assets.py --brand-dir ~/Desktop/brand --color '#0A84FF'
   ```
   (`--color` is omitted when the color comes from `color.txt` or auto-detection.) The script creates the intro assets, changes the colors in the working folder's `gen.py`, and picks the type of closing. The resulting `mark.png`, `mark_red.png`, `word.png` are written to `hf/assets/`.
3. The agent runs `gen.py` and shows snapshots of the intro (seconds 0.3 to 3.6) and the closing. If the color is not right, tell it the correct color and the agent re-runs step 2.

### Tips for preparing the PNGs

- The logo is shown as a **single-color silhouette** (white in the intro, brand color for the small icon), so a multi-color logo becomes one color. Detail inside the logo is only visible if that part is **transparent (a hole)**, not white.
- Trim the empty space around the logo (the script also trims automatically).
- The logo text should already be a PNG (not a font), without a small tagline if possible, so it stays readable in the video.
- Use `--name "AppName"` instead of `wordmark.png` if you do not have a logo text file (plain text is generated automatically).
- Make sure the brand color is bright enough that white is readable on top of it.

### Manual way (full control)

All settings are in the `BRAND / INTRO CUSTOMISATION` block at the very top of `gen.py` (in the working folder):

| Variable | Purpose |
|---|---|
| `C_MAIN`, `C_LIGHT`, `C_DARK` | background colors of the whole video (light, main and dark ends of the gradient) |
| `C_SOFT`, `C_KICK` | no longer used for the background; the "/" tile is white and card text is white |
| `C_RGB`, `C_DEEP_RGB` | legacy glow colors as `"r,g,b"` (kept for compatibility) |
| `MARK_W` | width of the logo symbol during the intro (px on the 1080 canvas) |
| `LS` | scale of the logo text; keep its height equal to the symbol (default 0.8155) |
| `LOCK_CY` | vertical position of the logo center (flash and ring follow) |
| `IC_W`, `IC_L`, `IC_T` | size and position of the small top-right icon after the logo flies |
| `BGM_VOL` | background music volume (default `0.16`, `0` = no music) |

Image assets in `hf/assets/` (overwrite the files if you prefer not to use the script): `mark.png` the **white** symbol, `mark_red.png` the symbol in the brand color (optional, no longer shown in the video because it would disappear on a red background), `word.png` the **white** text with the same height as the symbol (287 px).

Animation parameters that can still be changed without changing the concept (in the `opening logo reveal` section of `gen.py`): `FL` (second the comet lands/flashes), `WR0` (when the logo text closes), `SH0` and `SH_D` (when the screen shrinks into the phone and for how long), `FLY0`/`FLY1` (the logo flying to the top right), `CV0`/`CV1` (the colored screen fading into the app), the number of rays `NR`, the number of sparks (`range(22)`), the comet's angle and direction (`o-comet`). The length of the `logo_open` segment in `segments.json` (3.4 seconds) must be slightly longer than `FLY0` so the conversation list starts right after the phone screen opens; if the timings above are changed, adjust that number.

### Closing (outro)

Every video now ends the same way: the card content fades out, the white logo flies from the top right to the centre (1 s), then the wordmark (`word.png`) opens to the right while the symbol slides left, with a soft glow behind it. The Lottie splash is no longer played, so `outro.json` is optional and ignored. For a custom brand (no `splash.json`) the end card is empty and only the logo animation closes the video.

### What does not change

The caption accent colors (white, yellow, light green; they are light because the background is red), the highlight color and the font are not tied to the brand. The font is Inter from `assets/fonts` (Inter 400/500/600, copied from the app; weights above 600 use the 600 file, like the app). To use another font, replace the three `.ttf` files and the `@font-face` block in `gen.py`. Change accents under `RED, BLUE, YEL, GRN` and in the CSS if needed. Background music is an upbeat instrumental funk-pop track (`assets/bgm.mp3`, generated with ElevenLabs Music) at `BGM_VOL = 0.16` in the config block of `gen.py`; set `0` for no music. `gen.py` fits the track to the video automatically: it is trimmed for shorter videos, looped for longer ones, and faded in and out, so there is no length limit. To change the style, generate a new track with ElevenLabs Music and overwrite `assets/bgm.mp3` (prompt used: upbeat, confident funk-pop groove around 108 BPM, tight punchy drums with snappy snare and claps, slap-style funky bass, bright clean rhythm guitar chops, sparkling electric piano stabs, handclaps, catchy but unobtrusive hook, instrumental only, midrange kept open for the voice-over; for a calmer feel try a soft lo-fi groove around 88 BPM with felt piano and Rhodes instead). The intro SFX (`sfx_logo.mp3`, `sfx_whoosh.mp3`) and the sound when the logo moves up (`sfx_fly.mp3`) are still used; overwrite the file with the same name to replace them.

### Example prompts for a custom intro

Logo from a folder:
```
Use the suiteschat-tutorial-video skill. As usual, but with custom branding:
- Brand folder: ~/Desktop/brand (contains: logo.png, wordmark.png)
- Base color: #0A84FF (replaces SuitesChat red in the intro background, glow, top-right icon, and closing)
Run scripts/make_brand_assets.py with that --brand-dir and that --color,
show snapshots of the intro (0.3 s to 3.6 s) and the closing, and wait for my approval before the full render.
```

Logo attached in the chat (drag and drop the PNG files into the chat box together with the prompt):
```
Use the suiteschat-tutorial-video skill, with custom branding. The logo (symbol) and logo text
are attached as transparent PNGs: save them to the folder ~/Desktop/brand as logo.png and
wordmark.png (if you cannot access the original files, say so and I will send the path).
Base color: #0A84FF. Then run make_brand_assets.py with that --brand-dir and that --color,
show snapshots of the intro and the closing, and wait for my approval before the full render.
```

Without a color in the prompt (color detected from the logo):
```
Use the suiteschat-tutorial-video skill with custom branding from ~/Desktop/brand.
Detect the base color from the logo, tell me the result, and wait for my approval before the full render.
```

---

## Repo structure

```
SKILL.md              instructions for the agent (flow and rules)
reference.md          file formats, style decisions, pitfalls that have already happened
scripts/              init_workdir, record, to_cfr, transcribe_all, build_all, render, plus gen.py / build_master.py / mkcut.py / marks.py
templates/            example segments/narration/patches and Maestro flows (Reply Templates video)
assets/               red logo, lockup, Inter fonts (assets/fonts), background music (optional), SFX (logo, whoosh, fly, notification, tap), splash Lottie (only its end card content is used now)
docs/                 preview video for the README (preview.mp4, preview.gif, preview.jpg); refresh with scripts/update_preview.sh <rendered.mp4>
```

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `maestro: command not found` | PATH does not contain `~/.maestro/bin` | Add it to `~/.zshrc`, open a new terminal |
| Maestro cannot find the device | Simulator is not Booted or there are several devices | `xcrun simctl list devices booted`; use `--device <UDID>` |
| Flow fails at a certain button | Button text in the app differs from the flow | Check the exact text on screen, change the selector in `flows/main.yaml` |
| App does not open / wrong bundle id | `appId` in the flow does not match the installed app | Change `appId` in every `flows/*.yaml` (see A1) |
| Recording is empty or short | Simulator was closed / inactive while recording | Keep the Simulator window open; do not switch devices while recording |
| Highlight is off the element | Recording time vs action time is not calibrated, or `master.mp4` is stale | Re-run `scripts/build_all.sh`; ask the agent to calibrate with the tap frame |
| List/frame position is shifted | Device is not 1206x2622 | Use a Pro iPhone or ask the agent to adjust the constants in `gen.py` / `mkcut.py` |
| `Pillow` / `PIL` not found | A different Python is being used | `python3 -m pip install Pillow` with the same python3 |
| Voice-over fails to generate | ElevenLabs MCP not connected / credits used up | Check A4; do not re-run the same line repeatedly (it burns credits) |
| `hyperframes check` error | Overlapping tween / invisible element | Read the error message, ask the agent to fix `gen.py`; see the Pitfalls section in `reference.md` |
| Render is very slow or dies | Mac sleeping / out of RAM | Close heavy apps, make sure the Mac does not sleep, re-run `render.sh` |
| Audio too loud / too quiet | Volume in `gen.py` | Ask the agent to change `data-volume` for the SFX, or `BGM_VOL` if background music is on |

## Limitations

- iOS Simulator only. Android needs a different recording script and frame constants.
- The selectors in `templates/flows/` are for the Reply Templates screens; other features need new selectors.
- The notification SFX is an original tone, not the WhatsApp tone (copyright).
- Voice-over uses ElevenLabs credits; rendering uses quite a lot of CPU/RAM.
