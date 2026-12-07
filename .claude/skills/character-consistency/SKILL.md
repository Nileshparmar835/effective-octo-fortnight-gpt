---
name: character-consistency
description: Lock each character’s proportions, palette, voice, eyeline and acting across shots.
---

# Character Consistency

Give each character one canonical name, asset description, outfit color, rig and voice blend. Keep identity separate from expression. Use the same geometry constructor for every return. Max uses actor.max_rig, dark hair, orange hoodie and teal shoes. If changing wardrobe, document the story reason and implement one distinct look with a clear transition.

Map shots to speaker IDs. Use actors in lesson.json for direct dialogue. Put the speaker in visible and pass the jaw envelope only when the speaker is on camera. Preserve dominant hand, glance direction, relative height, hand target and prop side. Let the eyes lead a realization, then move the head, then the hand. Avoid repetitive bobbing.

Review the first neutral pose, the closest face, the peak reaction and the final pose as a row. Check eyebrow and eye intersections, outfit, voice and whether the mouth moves while someone else speaks. The validator catches inconsistent voice IDs, while appearance requires visual review.
