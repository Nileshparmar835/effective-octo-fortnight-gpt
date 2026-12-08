# Hindi and English narration after cloning

Open the repository in Claude Code. Ask for a film with one of these prompts.

    /direct-education Explain why a refrigerator feels warm at the back. Friendly Hindi with Supertonic 3, Roman captions. Write the script, generate voice, then animate and export.
    /offline-speech Maya 2 Native, English. Why does a cold can get wet? Make a 3D Short.
    /offline-speech Supertonic 3, Hinglish. Who hosts AWS? Voice only.

Claude writes the script and scene code. Local models synthesize speech. Python, ModernGL and FFmpeg render the film. Once installed, narration and rendering can run disconnected with a prepared lesson. Claude access and fresh web research have separate connectivity requirements.

## Clone with the weights

A regular clone contains Kokoro, Supertonic 3, Maya 2 Native, Mimi and ECAPA. The additional model payload is about 5.9 GB. Plan for about 18 GB of disk space for a normal clone with Git history, checked-out files and all reassembled weights, plus Python dependencies, render outputs and working space. Clone the branch containing this change or use main once merged.

Larger weights are stored as ordinary 48 MiB Git parts. Neither Git LFS nor a separate model host is needed. First synthesis automatically joins the selected engine's parts locally. Keep the tracked parts in place. To prepare all bundled speech assets explicitly, run these commands from the repository root even when disconnected.

    python fetch_models.py
    python install_speech.py supertonic3 maya2
    python install_speech.py supertonic3 maya2 --check

## One-time runtime setup

Use Python 3.11 or 3.12, Git, FFmpeg including ffprobe, and an OpenGL 3.3 driver with EGL on Linux. Run from the project root. Create a virtual environment with `python -m venv .venv`. Activate with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` in Bash. Select one engine below. Installing Python packages normally uses the internet. Prepare packages in advance for a disconnected machine.

### Supertonic 3 on CPU

One multilingual model, about 401 MB including all ten styles. English and Hindi share the same files.

    python -m pip install -r requirements-supertonic3.txt
    python install_speech.py supertonic3
    python install_speech.py supertonic3 --check

### Maya 2 Native on NVIDIA

Use Linux with an NVIDIA GPU, at least 8 GB VRAM and a CUDA 12.8 compatible driver. Allow about 5.49 GB for model data plus space for PyTorch and its dependencies. The upstream Python package is named maya3. The repository includes the Mimi codec and ECAPA encoder.

    python -m pip install -r requirements-maya2.txt
    python install_speech.py maya2
    python install_speech.py maya2 --check

The installer verifies the original byte counts and hashes in speech_models.json. It never downloads weights. The --check flag only validates ready-to-use files. If a tracked part is missing or corrupt, restore the indicated file from a complete Git checkout. If a reconstructed file is corrupt, move it aside and rerun the installer. Rerunning skips valid files. Neither provider needs an API key. Kokoro and optional ElevenLabs imports retain their existing routes.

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

Review the applicable terms before use or redistribution. See [model attribution and use restrictions](models/NOTICE.md). The repository includes upstream model cards and license notices. Reassembly preserves the original bytes.

- [Supertone Supertonic 3](https://huggingface.co/Supertone/supertonic-3) under [Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE) with use restrictions.
- [Maya Research Maya 2 Native](https://huggingface.co/maya-research/maya2-native) and [engine](https://github.com/MayaResearch/maya2-native) under Apache 2.0.
- [Kyutai Mimi](https://huggingface.co/kyutai/mimi) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [SpeechBrain ECAPA VoxCeleb](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) under Apache 2.0.
