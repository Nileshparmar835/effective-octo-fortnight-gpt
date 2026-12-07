# Friendly Hinglish for Claude and ElevenLabs

Use these commands inside Claude Code with the project open.

    /bunty-hinglish Script only. Fridge mein garam soup thanda kaise hota hai?
    /bunty-hinglish Voice only. Use ElevenLabs Bunty for episodes/bunty-can.
    /direct-education Use ElevenLabs Bunty in friendly Hinglish. Why do glasses fog up? Generate voice first, then make the video.

The default English workflow stays local with Kokoro. Bunty uses the user's connected ElevenLabs account and may consume credits. The voice ID is a user preference. Access depends on the account. The project ships no ElevenLabs credentials, cloned voice or vendor recordings.

## Run the example

1. Run `python bunty.py episodes/bunty-can/lesson.json` to create the request pack without generating audio. Claude can do this before creating any geometry.
2. Claude reads each request and calls the connected speech tool. In the official MCP server this can be text_to_speech. Only request fields go to the tool. The request includes voice_id, model_id, text, stability, speed and language. Adapt optional parameters to the live schema. The project never calls a paid API from Python.
3. Save each file under its generated stem in the episode's takes directory. Supported containers are MP3, WAV, M4A, OGG and FLAC. Use exactly one per stem. The manifest and takes are ignored by Git.
4. Run `python bunty.py episodes/bunty-can/lesson.json --import-audio`. FFmpeg decodes to 24 kHz mono. The importer retains actual clip lengths, adds the requested pauses, normalizes the assembled recording and writes build/narration.wav, beats.json, words.json and VoiceReport.txt.
5. Run `python make.py episodes/bunty-can/lesson.json` for the preview and add `--full` for verified export. The provider bypasses Kokoro and never selects another voice when clips are missing.

## Timing and performance

The human-readable [script](episodes/bunty-can/script.md) pairs Roman captions with the Hindi-English speech input. The localized episode reuses the sealed-can set. Each shot has one utterance. The project uses Eleven v3 as a compatible starting profile. Eleven v4 also accepts expressive cues. Choose the model your connector and voice actually support. The multilingual v2 profile strips tags. Direction words, pause lengths and speed are creative suggestions.

The scene boundaries use the decoded audio. For more precise timing place a file named STEM.words.json beside each take. Use one object per whitespace-separated Roman caption token, with times in seconds relative to that clip. Preserve punctuation. For the caption “Arre, dekho!” the file could contain

    [{"text":"Arre,","start":0.08,"end":0.39},{"text":"dekho!","start":0.48,"end":0.95}]

Map any character-level or forced alignment to the actual display tokens before importing. Hindi and Roman tokens may differ. Without that file, timing is estimated across non-silent audio blocks. This is not speech recognition. Audio identity and pronunciation require a listening check. Do not spend credits on forced alignment automatically.

## Research notes

Reviewed 7 December 2026. Connector features and available voices vary.

- [ElevenLabs prompting guide](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices) informed voice selection, punctuation, testing and context-sensitive delivery.
- [Audio tags](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4) and [pauses](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-can-i-add-pauses) describe short inline instructions and expressive-model pacing.
- [Model catalog](https://elevenlabs.io/docs/overview/models/) lists language capabilities. [Official MCP implementation](https://github.com/elevenlabs/elevenlabs-mcp/blob/main/elevenlabs_mcp/server.py) documents voice selection, model and file output options.
- [Forced alignment](https://elevenlabs.io/docs/overview/capabilities/forced-alignment) is an optional external service. It is not required by this importer.
