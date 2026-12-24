# Contributing

The most useful thing right now is a **built robot and a real mossy roof**.

- **Built one:** open an issue with photos or a video, the roof type and slope, how thick the moss was, and close-ups of the shingles before and after.
- **Something doesn't fit:** open an issue with the part name, your printer and a photo.
- **Code:** run the tests first.

```bash
pip install pytest
python -m pytest
```

- **Changing when the robot moves or brushes?** Those rules are in `firmware/brain.py`, and every one has a test. Keep it that way.
- **Changed a part:** include both the STEP and STL files, and check that it still prints on a 210 × 210 mm bed.
