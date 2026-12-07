# Production notes

## Episode contract

The lesson is UTF-8 JSON. Set renderer to cinema. Give each row a unique action ID, working title, spoken line of up to 38 words, speed between 0.75 and 1.30 and a key in sources. Use a factual, verified HTTPS reference. The checker tests URL structure only. Supply a default voice and any per-shot overrides in actors. The words in pronounce should be single tokens whose spoken expansions are easy to align. Test acronyms, numbers and names.

    ["question", "Where did it go?", "Wait. Where did the heat go?", 0.94, "cycle"]

The character and narrator are two performances. A question should slow down before the difficult word. Let new technical vocabulary breathe. Use the report to locate rapid lines. Rerecord instead of stretching finished audio. The reference narration uses a Michael and Eric blend, and Max uses Puck and Michael. All are synthetic voices in the same local pack.

## Art and camera

The reference episode defines a kitchen, a shallow bowl with steam, an animated refrigerator door, an exterior coil and an imagined cooling circuit. The kitchen uses warm light, soft-edged geometry, shaded materials and a depth-based outline. The cutaway uses a dark grid, cooler light and separate cues for heat and refrigerant. Timings and spacing are illustrative. Use the same sequence of decisions for a new topic, with original objects and motion.

Read stage3d.py and actor.py. The stage batches mesh instances, shades them in 3D and applies a depth-based contact and contour pass. Coordinates use Y up. Character height is about 2.8 world units. Use the same time base for body pose, grip and prop. Move the body into reach before sliding the object. Keep the hand target attached until contact with the support. Keep the camera on one side unless a reverse angle explicitly shows something new. Keep the eyes visible. Place the thought bubble in empty space, grow its mask and continue the same geometry in the next view.

The shot function receives stage, key, progress, seconds and jaw envelope. It returns a full-frame RGB image. The per-shot clock is normalized to the voice and pause. Trigger motion with ease((progress - start) / span). Hold the physical cause long enough to identify it. Avoid changing state between previews and full renders. All frames are drawn independently.

## Inspection and repair

Preview three positions per shot plus contact points, hand release, hinge sweep, eye line and the first full-frame thought view. Check the phase and direction of every arrow. Confirm that changes in pressure, phase, energy and motion stay distinct. Inspect close-ups and the full mechanism together. Check the final answer against the opening clue.

The audit decodes every frame to a 90 × 160 luminance sample. It flags low variance, runs of at least 30 near-identical differences, a mismatch in frame count, or a duration inconsistent with 30 fps. It measures integrated loudness and true peak. Verify additionally checks H.264/AAC, duration agreement, ordered captions, script coverage, dry audio and decoding. A deliberate still can trigger a warning. Investigate the cause before editing. An automated pass cannot establish artistic quality.
