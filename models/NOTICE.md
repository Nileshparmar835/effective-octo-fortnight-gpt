# Bundled and optional voice models

Maya, Mimi and ECAPA are downloaded separately during GPU setup. These files retain their upstream licenses. All large files marked `.part-NNN` have been split into byte ranges for Git storage. Joining them in numeric order restores the unmodified originals. Publisher revisions and integrity digests are recorded in [speech_models.json](../speech_models.json).

- [Supertonic 3 by Supertone](https://huggingface.co/Supertone/supertonic-3) is distributed under the [included Open RAIL-M license](supertonic3/LICENSE). Section 5 and all use restrictions in Attachment A apply to this model and its derivatives and are incorporated into the terms for its use and redistribution. Preserve the license, restrictions and notices with every redistribution.
- [Maya 2 Native by Maya Research](https://huggingface.co/maya-research/maya2-native) is distributed under [Apache 2.0](https://huggingface.co/maya-research/maya2-native/blob/main/LICENSE).
- [Mimi by Kyutai](https://huggingface.co/kyutai/mimi) is distributed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Retain this credit and license link. The codec weights are unchanged after reassembly.
- [ECAPA-TDNN by SpeechBrain](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) and the existing Kokoro assets use [Apache 2.0](LICENSE-Apache-2.0.txt).

Read each upstream model card for upstream credits and model-specific information.
