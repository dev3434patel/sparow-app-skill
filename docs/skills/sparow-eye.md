# Eye: `sparow-eye`

Measure the finished screen instead of guessing.

![Eye: a question and the result](../images/sparow-eye.png)

## Use it when

- Before a release, a review or a pull request.
- You have only a screenshot of an app.
- A web app, an Android phone on the cable, or source code.
- Two designers disagree about "too pale".

## Say this

> Is this screen ready? Measure it.

> Check this screenshot of my competitor.

> What is wrong with the sizes in this SwiftUI folder?

## Have ready

A page or its address, a screenshot, a connected Android phone, or the source folder.

## You get

- Contrast, touch areas, spacing, text sizes, covered and cut text, as numbers.
- A picture with each fault marked.
- What the eye lands on first, second and third (an estimate).

## It will not

- Say whether a screen is beautiful.
- Call a screen accessible because the numbers are right.

## The tool inside

[`eye.py`](../../skills/sparow-eye/scripts/eye.py) measures a web page, an Android screen, a screenshot or source code and marks each fault on a picture. It also works alone:

```bash
python3 skills/sparow-eye/scripts/eye.py web page.html --out eye
```

[Download this skill](../../downloads/sparow-eye.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
