# How It Works | Character-led 3D explainers

A curious person, a real-world clue and a trip inside the mechanism. This studio creates vertical 3D educational films locally with Python, ModernGL, Kokoro and FFmpeg.

## Fast clone and automatic setup

    git clone --depth 1 --single-branch https://github.com/Nileshparmar835/effective-octo-fortnight-gpt.git studio
    cd studio
    python setup_studio.py

Claude should run setup immediately after cloning. Plain Git performs only the checkout. Use the shallow clone above because older commits still contain 5.49 GB of Maya assets. Setup selects CPU or NVIDIA automatically. Use `python setup_studio.py --mode cpu` to skip Maya even on a GPU machine.

## Offline Hindi and English

    /direct-education Supertonic 3, friendly Hinglish. Why does a fridge feel warm at the back? Script first, voice next, then the full 3D video.

[Install Supertonic 3 or Maya 2 Native and try the bilingual example](OFFLINE.md). Supertonic runs on CPU. Maya requires Linux and an NVIDIA GPU. Kokoro and Supertonic ship in Git. The setup script installs Maya separately on compatible machines. See the [included licenses and use restrictions](models/NOTICE.md). New offline Hindi and Hinglish requests use Supertonic by default.

## Friendly Hinglish narration

    /bunty-hinglish Script only. AC room ko thanda kaise karta hai?
    /direct-education Use ElevenLabs Bunty in friendly Hinglish. Explain how a fridge works. Voice first, then video.

[Connector setup and timing](BUNTY.md) · [Read the full sample](episodes/bunty-can/script.md) · [Claude skill](.claude/skills/bunty-hinglish/SKILL.md)

Bunty is optional and may consume ElevenLabs credits. Local Kokoro remains the default for unspecified English episodes. The new sample contains the script and render instructions. It does not include paid recordings.

## New production example

**[Watch the sealed-can Short](demo/drops/Sealed-Can.mp4)** · [Complete timed script](demo/drops/script.md) · [Hook workshop](episodes/drops/hooks.md) · [Decoded review frames](demo/drops/review.jpg) · [Direction plan](episodes/drops/direction.json)

![Max compares a chilled and a room-temperature can](demo/drops/preview.jpg)

The studio now has 25 Claude skills. Run `/complete-script Why does a cold can get wet?` for script development, or use `/direct-education` with your topic for the complete film. The [production contract](DIRECTION.md) covers camera moves, light direction, caption placement, asset state checks and encoded-frame review.

    python -m unittest discover
    python make.py episodes/drops/lesson.json
    python make.py episodes/drops/lesson.json --full

## Earlier example

**[Watch the refrigerator demo](demo/fridge/Fridge.mp4)** · [Storyboard](episodes/fridge/storyboard.md) · [Sources](episodes/fridge/research.md) · [Production checks](demo/fridge/audit.json)

![Twelve frames of Max and his refrigerator](demo/fridge/preview.jpg)

## Direct a new film with Claude Code

Open this folder and enter

    /direct-education Why does a bicycle stay upright while moving?

Claude researches the question, writes the dialogue and implements the topic-specific action in an episode module. The renderer animates the authored scene. A prompt is handled by Claude Code. Python alone does not write scripts or design new mechanisms. Claude access and research are separate from the free local tools.

## Install once

Use Python 3.12 with FFmpeg and ffprobe on PATH, including libx264 and AAC. For Windows use a current desktop graphics driver with OpenGL 3.3 or newer. Linux uses EGL and supports Mesa software rendering without a dedicated GPU. Install libegl1 and libgl1-mesa-dri on Debian or Ubuntu. Use espeak-ng if requested by the phonemizer.

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python fetch_models.py

On Linux or macOS activate with `source .venv/bin/activate`. Both the [Kokoro INT8 model and all 54 voices](models/) ship with the repository. The existing command `python fetch_models.py` checks the local files against SHA-256 digests without accessing the network. Once dependencies are installed, speech and rendering work offline.

## Rebuild the refrigerator film

    python make.py episodes/fridge/lesson.json
    python make.py episodes/fridge/lesson.json --full

The preview writes a 12-shot contact sheet, a 36-frame motion sheet and the dry voice track. The full route encodes a candidate at 1080 × 1920, 30 fps and verifies it before replacing build/video.mp4. The GitHub demo is a smaller 540 × 960 viewing copy. The build directory also contains captions.srt, mix.wav, narration.wav, beats.json, words.json, audit.json and VoiceReport.txt. Duration comes from the actual voice samples plus pauses.

## How the pipeline works

1. Run `python new_film.py "Your question"`. It protects existing episodes. Fill the lesson and replace the unfinished test geometry in scenes.py. See [the production guide](PRODUCTION.md).
2. Run `python preflight.py episodes/SLUG/lesson.json` to validate fields, source links, speaker keys and the scene entry point. Review external Python before executing it.
3. Run make.py for the preview. Inspect the frames, listen to the voices, fix the scene and repeat. Use cinema.py directly only with unchanged narration and timing.
4. Render with --full. Use `python verify.py episodes/SLUG` and `python audit.py episodes/SLUG/build/video.mp4` for independent checks. Read the source notes and watch the action in real time.

The reference was rendered on Linux with Mesa llvmpipe. Other platforms have not been tested. Visual plausibility, understanding, pronunciation, collisions and factual accuracy still require human review. The character uses a simple jaw envelope rather than phoneme-specific lip poses.

The [original AWS project](AWS-Guide.md) remains available. Existing lessons without the cinema renderer use its 2D path. This is a rework of [Flash Studio](https://github.com/Nileshparmar835/fictional-funicular) with its local ONNX timing engine, voice assets and Open Sans font. See models and assets for the accompanying notices.
