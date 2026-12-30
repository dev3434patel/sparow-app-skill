# Studio: `sparow-studio`

A small design team for a screen that matters.

![Studio: a question and the result](../images/sparow-studio.png)

## Use it when

- The first screen people see, or the one that earns money.
- Several people want different designs.
- A whole flow with many screens.
- A last strict check before launch.

## Say this

> Give this onboarding to the design team.

> Which of these two designs is better? Judge blind.

> Is this flow ready to ship?

## Have ready

What the screen is for, your brand, and what you like and hate.

## You get

- Two or three really different directions as pictures.
- A blind vote, so nobody defends their own design.
- A gate that stays closed while a fault is open.

## It will not

- Let the maker approve their own work.
- Start five agents for a button colour.

## The tool inside

[`studio.py`](../../skills/sparow-studio/scripts/studio.py) hides which design is whose, counts the votes, and keeps the gate closed while a fault is open. It also works alone:

```bash
python3 skills/sparow-studio/scripts/studio.py blind calm.png bold.png --out vote
```

[Download this skill](../../downloads/sparow-studio.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
