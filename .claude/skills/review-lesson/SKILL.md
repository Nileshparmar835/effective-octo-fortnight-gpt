---
name: review-lesson
description: Review the story, animation, source claims, sound and encoded result.
---

# Review Lesson

Run python preflight.py episodes/SLUG/lesson.json. Review the complete script against sources, especially units, cause versus correlation and exceptions. Check the preview, early/middle/late motion sheet, contact frames, phase changes and final reaction. Ask whether the action reads without audio and whether the answer makes sense without visuals. Fix anything ambiguous. Run python make.py episodes/SLUG/lesson.json --full. The production path verifies a candidate before replacing the final MP4. Read audit.json and VoiceReport.txt. Decode a sample from every scene. Record warnings, remaining issues and checks actually performed. Keep the MP4, transcript and preview easy to find.
