---
name: lighting-director
description: Direct scene lighting, material response, depth and contact shadows.
---

# Lighting Director

Choose a visible source such as the cafe window. Put a nonzero XYZ direction toward it in sets.NAME.light. Override shots.ID.light only when the set or scale warrants a change. Verify rendered faces after changing the direction. Preserve the light side across cuts.

The stage uses a directional key, warm rim, smooth diffuse response, view-dependent highlights and a depth-based contour pass. Tune the positive shine argument per material. Reserve bright glints for moisture, metal or glass. Use a flattened, darker support shape for contact when appropriate. Use explicit geometry for a reflected object if the story depends on seeing it. The shader does not simulate ray-traced reflections or automatically cast physical shadows.

Compare a room frame and the cutaway at thumbnail size and in grayscale. Watch for glowing skin, clipped whites, dark eyes and shadows detached from feet. Adjust key direction, material, background or the contact shape, render the same frame and compare.
