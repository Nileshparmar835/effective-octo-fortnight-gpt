---
name: repair-film
description: Diagnose and repair rendering, timing or delivery failures.
---

# Repair Film

If EGL fails on Linux, install Mesa EGL and try LIBGL_ALWAYS_SOFTWARE=1. On Windows use current graphics drivers with desktop OpenGL 3.3. Do not silently replace real 3D scenes with flat slides. If model validation fails, move the suspect file aside, restore the affected file with git restore -- models/FILENAME and run python fetch_models.py. If a source fails to open, research a replacement and revise the claim. A voice or script edit requires make.py again. For geometry-only fixes with unchanged audio, use python cinema.py episodes/SLUG/lesson.json then repeat with --full. Inspect a flagged freeze in context. Change the action or camera deliberately. Do not add jitter to pass a test. Keep the last verified export until the replacement passes.
