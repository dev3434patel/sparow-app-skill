# Tokens: `sparow-tokens`

One brand colour in, a complete theme out.

![Tokens: a question and the result](../images/sparow-tokens.png)

## Use it when

- A new app needs colours, text sizes and spacing.
- Dark mode was made by hand and looks muddy.
- The same blue exists in nine versions in the code.
- The accent colour should come from a photo.

## Say this

> Our colour is #0F766E. Make the theme.

> Take the accent colour from this photo.

> Check our own colour file.

## Have ready

One brand colour, and the frameworks you use.

## You get

- Colours for light and dark that can be read.
- Four text sizes, an 8-point grid, corners, glow, glass and motion.
- Theme files for iOS, Android, Flutter, React Native and the web.

## It will not

- Replace your brand colour with a nicer one.
- Pass a pair that is too pale.

## The tool inside

[`tokens.py`](../../skills/sparow-tokens/scripts/tokens.py) builds, checks and exports the theme, and reads the main colour from a photo. It also works alone:

```bash
python3 skills/sparow-tokens/scripts/tokens.py make --brand "#0F766E" --out design
```

[Download this skill](../../downloads/sparow-tokens.zip) · [Setup](../setup.md) · [All skills](../../README.md#the-skills)
