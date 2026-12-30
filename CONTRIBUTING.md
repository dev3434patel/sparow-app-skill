# How to contribute

A screen that came out badly helps the most. Open an issue with the request, the picture and what you expected.

For a change to a skill:

1. Edit the files in `skills/`. The shared helper is `tools/appkit.py`, never its copies.
2. Run `python3 tools/build.py`. It copies the helper and makes the ZIP files in `downloads/`.
3. Run `python3 -m unittest discover -s tests`.
4. In the pull request, show one screen before and after the change.

Keep a rule short and say why it is there. New numbers need a source in the [platform notes](skills/sparow-screen/references/platforms.md).
