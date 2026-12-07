---
name: review-lesson
description: Inspect the animation, test understanding and verify the export.
---

# Review Lesson

Inspect every preview panel, then watch motion at critical transitions. Ask what changed, why, and what a novice might wrongly infer. Fix ambiguous transitions, missing units, unsafe margins or unsupported claims. Run python make.py episodes/SLUG/lesson.json --full. Check the final MP4 with verify.py and the caption text against speech. Inspect frames extracted from the encoded file. Save a review log listing real checks and any remaining limitations. Deliver the video and preview only after fixing failures.
