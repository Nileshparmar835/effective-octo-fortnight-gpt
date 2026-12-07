---
name: animate-lesson
description: Implement time-based 3D scenes with camera moves and physical cutaways.
---

# Animate Lesson

Implement shot(stage,key,p,t,talk) in episode scenes.py. Return one 1080 by 1920 RGB Pillow image. p is scene progress, t is absolute seconds. Camera motion is computed in world space through stage.shoot(eye,target,vertical_fov). Use V and rot from stage3d. A shoot consumes the draw list. Rebuild it each frame. Use a slow dolly or orbit to reveal depth. Avoid a spinning object as filler. Derive motion analytically from time with repeatable seeds so random-access previews match full renders.

Use headings only for technical terms. Keep key action roughly inside x 90–960 and y 355–1400. Never cover a face with captions. Show flow direction through connected pipes. For processes with multiple simultaneous variables, separate changes into distinct shots. Inspect motion.jpg at phone size, then inspect action frames around the actual keyword.
