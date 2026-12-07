---
name: direct-character
description: Animate a 3D human learner with coherent acting.
---

# Direct Character

Read actor.py. max_rig takes stage, seconds, world root position, torso yaw, head yaw and two world hand targets. Angles are radians. Limit expressions to one clear thought per beat. Set gaze first, then move the head, then act. Animate approach, grasp, release and recovery. Keep a consistent hairstyle and outfit across cuts. If a new cast is needed derive an episode-local rig with matching joint conventions. For first-person rows pass the measured talk envelope to the mouth. For outside narration keep the mouth at rest. The envelope models jaw movement, not individual phonemes. Leave a silent beat for recognition and finish with a visible reaction.
