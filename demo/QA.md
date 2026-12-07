# Demo review

Full decode passed with FFmpeg. 1,680 H.264 frames at 30 fps, 1080 × 1920, AAC at 48 kHz. The audio and video lengths agree within 0.1 seconds. All 40 SRT cues are ordered and match the script. Integrated loudness measured −17.1 LUFS and true peak −1.5 dBTP. Inspected all storyboard panels and eight sampled decoded frames. Corrected a label collision before export. No listening test was performed. Word timing is approximate, particularly for abbreviations.

A second two-beat smoke test ran through make.py and verify.py at 5.47 seconds. It raised expected low-variation warnings for the short delivery sample.
