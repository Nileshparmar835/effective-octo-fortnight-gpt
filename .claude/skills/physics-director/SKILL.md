---
name: physics-director
description: Define forces, supports, direction and timing for physically readable animation.
---

# Physics Director

Before animating, name the quantity that changes, its cause and its constraint. Pick a consistent scale. Distinguish elapsed seconds from normalized scene progress. Use seconds for velocity or gravity and progress for storytelling. direction.fall(distance,seconds,g) gives a bounded constant-acceleration displacement. A real sliding droplet also has adhesion and drag. Treat a simplified trajectory as illustrative and explain that limit in research.md.

For a carry, attach grips to the prop until the support takes its weight. For a hinge, transform around the actual pivot. For two merging spherical drops, use the cube root of the sum of cubed radii as a visual volume check. Do not double-count both inputs after the merge. For flow, specify what the dots and arrows mean separately and preserve direction across cuts.

Sample before contact, at release and at rest. Check for teleportation, penetration or movement before its cause. Test again at two frame rates by evaluating the same timestamps. Record any intentional change of time or scale.
