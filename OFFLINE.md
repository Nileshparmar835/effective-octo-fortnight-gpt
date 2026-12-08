# Hindi and English narration after cloning

Open the repository in Claude Code. Ask for a film with one of these prompts.

    /direct-education Explain why a refrigerator feels warm at the back. Friendly Hindi with Supertonic 3, Roman captions. Write the script, generate voice, then animate and export.
    /offline-speech Maya 2 Native, English. Why does a cold can get wet? Make a 3D Short.
    /offline-speech Supertonic 3, Hinglish. Who hosts AWS? Voice only.

Claude writes the script and scene code. Local models synthesize speech. Python, ModernGL and FFmpeg render the film. Once installed, narration and rendering can run disconnected with a prepared lesson. Claude access and fresh web research have separate connectivity requirements.

## First setup

Use Python 3.11 or 3.12, Git, FFmpeg including ffprobe, and an OpenGL 3.3 driver with EGL on Linux. Use a shallow clone to skip older commits containing Maya assets.

    git clone --depth 1 --single-branch https://github.com/Nileshparmar835/effective-octo-fortnight-gpt.git studio
    cd studio
    python setup_studio.py

Claude follows CLAUDE.md and runs the last command on a fresh production checkout. Git itself only checks out files. Setup creates .venv, verifies Kokoro and assembles the bundled Supertonic 3 parts. Activate with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash. Python package installation needs internet access on a fresh machine.

### Automatic Maya installation

On Linux the script checks the first GPU with nvidia-smi for an 8 GB class NVIDIA card and CUDA driver support of 12.8 or newer. It installs the pinned Maya engine from GitHub and uses curl to retrieve about 5.49 GB from Hugging Face, plus space for PyTorch and runtime dependencies. Maya includes the Mimi codec and ECAPA speaker encoder. These files stay in ignored local model folders. On other machines setup skips Maya. Use `--mode cpu` to opt out or `--mode maya` to override detection on a known compatible machine.

To resume only the Maya weight transfer, run `python install_speech.py maya2 --download`. Downloads use pinned revisions and are checked against speech_models.json before publication. Rerunning skips verified files. If a completed file fails verification, move it aside and retry. An existing checkout with assembled Maya files can reuse them.

### Disconnected use

Once setup succeeds, synthesis and rendering need no model network access. Ordinary narration never initiates a download. To verify installed models locally, run the last command only if Maya was installed.

    python fetch_models.py
    python install_speech.py supertonic3 --check
    python install_speech.py maya2 --check

## Try a complete episode offline

    python speech_example.py supertonic3 hi
    python narrate.py episodes/can-supertonic3-hi/lesson.json
    python make.py episodes/can-supertonic3-hi/lesson.json
    python make.py episodes/can-supertonic3-hi/lesson.json --full

Change hi to en or supertonic3 to maya2 consistently for another version. The first command creates a new episode once and refuses to overwrite it. The other commands can be repeated. Look in that episode's build directory for narration.wav, beats.json, words.json, preview.jpg and video.mp4. Each shot gets measured audio duration and estimated word timings. Changed speech, speed, language or voice regenerates the affected take. To request a fresh read, remove the corresponding generated WAV under build/PROVIDER.

## Write an original film

Run `python new_film.py --provider supertonic3 --language hi "Warm fridge"`. Use an ASCII title for the folder slug. Follow [the production plan](DIRECTION.md) and [the Claude workflow](.claude/skills/offline-speech/SKILL.md). In lesson.json each row contains the shot ID, heading, visible caption, speed and source key. A partial example follows.

```json
{
  "provider": "supertonic3",
  "language": "hi",
  "voice": "M1",
  "actors": {"question": "M1"},
  "scenes": [["question", "The clue", "Fridge ke peeche itni garmi kyun hai?", 1.0, "primary"]],
  "performance": {"question": {"spoken": "फ्रिज के पीछे इतनी गर्मी क्यों है?", "pause": 0.32}}
}
```

Use M1 through M5 or F1 through F5 for Supertonic. Maya defaults to Ahana. Choose a named entry supporting the desired language in models/maya2/voices/voices.json, such as Siddhant. Per-shot language overrides belong inside performance. Use en for English and hi for Hindi with Devanagari speech. Keep captions Roman for the current font. For English the caption doubles as speech by default. Set speed from 0.75 to 1.3 and pause from 0 to 3 seconds. Supertonic controls speed directly. Maya uses FFmpeg tempo adjustment. Keep acting directions outside spoken text.

## Model credits and terms

Review the applicable terms before use or redistribution. See [model attribution and use restrictions](models/NOTICE.md). The Maya download includes upstream model cards and available licenses.

- [Supertone Supertonic 3](https://huggingface.co/Supertone/supertonic-3) under [Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE) with use restrictions.
- [Maya Research Maya 2 Native](https://huggingface.co/maya-research/maya2-native) and [engine](https://github.com/MayaResearch/maya2-native) under Apache 2.0.
- [Kyutai Mimi](https://huggingface.co/kyutai/mimi) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [SpeechBrain ECAPA VoxCeleb](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) under Apache 2.0.
