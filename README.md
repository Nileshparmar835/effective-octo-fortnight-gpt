# How It Works
A local animation studio for Claude Code. Start with a question, trace one concrete example, then show the mechanism underneath. The finished example follows a pizza menu from a phone to an EC2 instance and back.

[Watch the demo](demo/Who-hosts-AWS.mp4) · [See all 12 shots](demo/preview.jpg) · [Read the script](episodes/aws/storyboard.md) · [Check the evidence](episodes/aws/research.md)

## Start in Claude Code

Open this directory and enter

    /direct-education How does a refrigerator move heat out of the food compartment?

Claude researches and writes each lesson, designs the objects, implements episode-specific animation and runs the local tools. The Python renderer needs an authored lesson and drawing module. It does not call a language model. Rendering uses the locally cached Kokoro model and voices, an original synthesized music bed, Pillow and FFmpeg. Claude access and web research are separate.

## Setup and replay

Use Python 3.12, FFmpeg and ffprobe on PATH with libx264 and AAC support. From the root, run

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python fetch_models.py
    python make.py episodes/aws/lesson.json
    python make.py episodes/aws/lesson.json --full

On macOS or Linux activate with `source .venv/bin/activate`. Install espeak-ng if the phonemizer reports a missing library. The model setup downloads two files from the source repository at the pinned commit and verifies SHA-256 before use. Subsequent rendering is offline. The first make.py command generates narration, timing, captions and a preview. The full build regenerates narration, encodes MP4 and checks both streams, captions and timing. Results live in episodes/aws/build. To reuse unchanged narration after drawing edits run `python render.py episodes/aws/lesson.json --full` followed by `python verify.py episodes/aws`.

## Make another lesson

Run `python new_video.py "How does a fan work"`. Fill in the generated lesson.json and scenes.py. The empty lines and source placeholder deliberately prevent an unfinished lesson from rendering. Review episode Python before running it, as it executes locally.

Each scene row has five ordered fields

    ["spin", "Moving air", "The tilted blades push air forward.", 1.02, "primary"]

The first field selects a drawing in draw(stage, key, progress). The second is a heading. The third is spoken and captioned. The fourth controls speed from 0.75 to 1.30. The last references a verified HTTPS URL in sources. Use short, natural clauses. A pronounce dictionary can expand individual tokens for speech. Check the resulting caption times because phoneme groups and printed words can differ. Voice accepts a Kokoro ID or a weighted blend such as am_michael:0.8,am_eric:0.2.

The stage is 1080 × 1920. Stage.t is elapsed seconds and progress runs from 0 to 1 for the current beat. Stage.d is a Pillow drawing context. See art.py for reusable primitives. Add as many scenes as the explanation needs. The final frame count follows the recorded samples and pauses. Keep foreground action in the middle, above the captions. Preview and adjust pacing before delivery.

## Origin and dependencies

Adapted from [Flash Studio](https://github.com/Nileshparmar835/fictional-funicular/tree/97e2b33427c381455617476b348e61a3a5104bbb). Retains its ONNX timing helper, adapted voice synthesis, Kokoro v1 INT8 model, voice pack and Open Sans ExtraBold with the supplied notices in models and assets. The film archive, mystery-specific direction and previous episodes are excluded. The new illustration and production pipeline targets educational shorts. Keep the pinned Kokoro graph with duration_graph.py because the helper relies on its internal timing output.

The bundled demo is 56 seconds. Review details are in demo/QA.md.
