---
name: sparow-tokens
description: Make a complete app theme from one brand colour, light and dark, with every contrast calculated, four text sizes, 8-point spacing, radius, soft shadow, glass, glow and motion, ready for SwiftUI, Jetpack Compose, Flutter, React Native, CSS and Tailwind. Use when the user says "make a theme", "design tokens", "design system for my app", "dark mode", "my colours look off", "which colours fit my brand", or starts an app that has no theme yet.
---

# Sparow Tokens

An app looks made by one hand when every colour, size and gap comes from one short list. An AI that picks them while it codes ends with 9 text sizes, 23 greys and white words on a light button. Here the colours are calculated until they can be read.

## 1. Look first

Only dark mode asked for? Then the light screen stays exactly as it was, and in dark each layer (page, card, bar) must be told apart at a glance.

Does the project have a theme already? Then read it and repair it, don't put a second one beside it. Only one accent colour is known, or none? Take it from the logo, or propose three from what the app is about and say which you chose. Don't pick violet or a blue-violet blend because you know nothing better.

## 2. Make

```
python3 "<skill-folder>/scripts/tokens.py" make --brand "#0FB5A6" --out design
```

It writes `tokens.json` and theme files for all platforms. Keep the one the project needs and wire it in as the project's own theme. Read its notes: if the brand colour is too pale for icons on white, `brand-text` is the version that works.

| Token | Use |
|---|---|
| `bg`, `surface`, `raised` | page, card, sheet. In dark mode higher means lighter, no shadow |
| `text`, `text-soft` | all words. `text-soft` is the lightest grey allowed |
| `brand` + `on-brand` | **one** filled button a screen, and the active mark |
| `brand-text` | links, icons and small words in the brand colour |
| `good-text`, `warn-text`, `danger-text` | meaning, always with a word or icon. Is the brand itself red, green or amber? Then the meaning needs a second sign, and a big brand area must not look like an alarm. If the app ranks things (critical, today, planned), give each level its own named tokens |
| `line` / `control-line` | decoration / edge of a field or button (3:1) |
| `title` 24, `body` 16, `label` 14, `note` 12 | the only four sizes. More rank comes from weight and colour |
| `space` 4, 8, 16, 24, 32, 48, 64 | 4 only between an icon and its word; 16 page margin on phones |
| `touch` 48 | smallest area a finger gets, even if the icon is 24 |
| `glass`, `glow`, `shadow` | see sparow-screen. Glass only over photo, video or map; glow only in dark mode |

On the demo screen too every colour comes from a token, white included. Text sizes are set in units that grow (`sp`, text styles, `rem`), so they follow the size the person chose on the phone. A big number, a clock or a score may be larger once a screen: name it `display` and say why.

## 3. A photo behind the controls

```
python3 "<skill-folder>/scripts/tokens.py" photo cover.png
```

It gives the ambient light from the photo and the scrim that white words need at the top and bottom. People will load a white photo one day, so plan for that one.

## 4. After every change

Change `tokens.json`, then run `export` (it calculates all pairs again). `check` alone only calculates. A pair that fails is changed, never excused with "it looks fine".

Show the person the result as **a real screen of their app**, light and dark: what their customer sees first, with one confident area in the brand colour, a card, a field with a mistake in it, selected and switched-off parts. Not a list of hex codes and not a sheet of loose parts. Check the focus ring on the brand area too. Neutrals should lean towards the brand's warmth, not plain grey. Say which colour you moved away from their brand, and why.

The tool needs Python 3.8 or newer and nothing else (JPG photos need Pillow). If you can't run code, use the table and calculate each contrast pair with the WCAG formula.
