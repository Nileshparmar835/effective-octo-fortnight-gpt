---
name: stage-contact
description: Check grasp, carry, foot placement, collision and release.
---

# Stage Contact

Use one world-space transform for the prop. Attach hand targets to two named offsets until release. Carry the prop level. Move the root closer when the hand would reach unnaturally far. End the move with a support surface matching the prop bottom. When control moves from hand to shelf, compare both transforms at the handoff. Keep the object on the shelf while hands withdraw. Animate hinges around their actual edge. Do not swing a door through a held object. Inspect frames just before, at and after contact and during the widest step. Use a side view to diagnose clipping. Change the staging or camera if a contact cannot be read.
