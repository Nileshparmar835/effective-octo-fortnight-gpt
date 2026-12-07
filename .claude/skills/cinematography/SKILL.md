---
name: cinematography
description: Compose and animate motivated 9 by 16 camera shots from a timed script.
---

# Cinematography

Begin where the evidence is visible. Choose a two-shot for a comparison, an insert for contact, a close-up for the question and a matched entry for a cutaway. Reverse only to reveal something new. Keep screen direction stable for a comparison or a moving signal.

Write from and to as [eye, target] vector pairs and fov as vertical degrees. Use roughly 35–45 degrees for natural framing. The runtime interpolates with smoothstep and passes stage.camera to stage.shoot(*stage.camera). Inspect the actual endpoints and midpoint. Avoid passing through the subject, crossing the look target or cutting off a hand. Start a camera move shortly before the cause, settle on the effect and let the viewer read it. Do not move every axis just because it is possible.

Pick caption_y per shot and inspect with the longest real caption. Put the final camera near the opening only when the returning view now has new meaning. Compare the first and last decoded frames side by side.
