<p align="center"><img src="docs/images/hero.webp" alt="Sparow App Skill. App screens people want to touch. Works with ChatGPT, Google Antigravity and Claude." width="100%"></p>

<p align="center">
<a href="#before-and-after"><b>Before and after</b></a> ·
<a href="docs/setup.md"><b>Setup</b></a> ·
<a href="#which-one-do-i-need"><b>Which one?</b></a> ·
<a href="#the-skills"><b>The skills</b></a> ·
<a href="#the-five-rules"><b>The five rules</b></a> ·
<a href="#try-it-in-a-minute"><b>Try it</b></a> ·
<a href="#tested"><b>Tested</b></a>
</p>

# Sparow App Skill

Five skills for people who build apps with AI and want screens that look decided, not generated. They work in ChatGPT, Google Antigravity and Claude, for SwiftUI, Jetpack Compose, Flutter, React Native and the web.

Most weak screens do not lack effects. They have six things that shout. These skills decide first what a person must see, build it with real content, break it on purpose, and then **measure the finished screen**.

## Before and after

<img src="docs/images/pair-cake.webp" alt="Birthday cake order, before and after: the cake fills the first look, sizes and prices stand in one row." width="100%">

<p align="center"><sub>Birthday cake order: <a href="examples/first/cake.html">before</a> · <a href="examples/premium/cake.html">after</a></sub></p>

<img src="docs/images/pair-greenhouse.webp" alt="Greenhouse at night, before and after: one large temperature, three calm values, one main action." width="100%">

<p align="center"><sub>Greenhouse at night: <a href="examples/first/greenhouse.html">before</a> · <a href="examples/premium/greenhouse.html">after</a></sub></p>

<img src="docs/images/pair-walk.webp" alt="Dog walk, live, before and after: a park with the route and the dog, and the minutes until home." width="100%">

<p align="center"><sub>Dog walk, live: <a href="examples/first/walk.html">before</a> · <a href="examples/premium/walk.html">after</a></sub></p>

<img src="docs/images/pair-report.webp" alt="Report a street problem, before and after: three steps of a form become one screen with a pin on the street." width="100%">

<p align="center"><sub>Report a street problem: <a href="examples/first/report.html">before</a> · <a href="examples/premium/report.html">after</a></sub></p>

**What you see.** "Before" is the first screen an AI made with these skills in the tests. "After" is a second design round with the same five rules and 3D artwork of its own, made in Blender. The businesses are invented, and the test numbers below belong to the first screens only. To try a screen, download the repository and open its page in a browser.

## Get started

| Your app | Do this |
| --- | --- |
| **ChatGPT** | [Download a ZIP](downloads), then Plugins, Skills, Add, Upload from your computer |
| **Google Antigravity**, **Codex** | Run the command below |
| **Claude app** | [Download a ZIP](downloads), then Customize, Skills, Upload a skill |
| **Claude Code** | `/plugin marketplace add dev3434patel/sparow-app-skill`<br>`/plugin install sparow-app-skill@sparow-app-skill` |

```bash
npx skills add dev3434patel/sparow-app-skill
```

The [setup guide](docs/setup.md) has every step, also without Node.js. No key and no sign-up are needed for the skills.

## Which one do I need?

| Your situation | Skill |
| --- | --- |
| A new screen, or an ugly one | [`/sparow-screen`](docs/skills/sparow-screen.md) |
| Is it finished? Is it readable? | [`/sparow-eye`](docs/skills/sparow-eye.md) |
| What happens without network, data or luck? | [`/sparow-states`](docs/skills/sparow-states.md) |
| Colours, dark mode, text sizes, theme files | [`/sparow-tokens`](docs/skills/sparow-tokens.md) |
| A whole flow, or the one screen that decides | [`/sparow-studio`](docs/skills/sparow-studio.md) |

You do not have to remember names. Say "make this checkout look better" and the right one starts. They pass work to each other: tokens make the colours, screen uses them, states fills the gaps, eye measures.

<img src="docs/images/steps.png" alt="Decide in six lines. Build and break it. Measure, then fresh eyes." width="100%">

## The skills

Select a picture for its guide: when to use it, what to say, what you get.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/skills/sparow-screen.md"><img src="docs/images/sparow-screen.png" alt="Screen. Design one excellent screen, or repair an ugly one."></a></td>
<td width="50%" valign="top"><a href="docs/skills/sparow-eye.md"><img src="docs/images/sparow-eye.png" alt="Eye. Measure the finished screen instead of guessing."></a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/skills/sparow-states.md"><img src="docs/images/sparow-states.png" alt="States. Find the moments nobody drew, and break the screen on purpose."></a></td>
<td width="50%" valign="top"><a href="docs/skills/sparow-tokens.md"><img src="docs/images/sparow-tokens.png" alt="Tokens. One brand colour in, a complete theme out."></a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/skills/sparow-studio.md"><img src="docs/images/sparow-studio.png" alt="Studio. A small design team for a screen that matters."></a></td>
</tr>
</table>

## The five rules

Everything here rests on five rules. The skills add what professionals do on top of them.

| Rule | In short |
| --- | --- |
| **Order** | One thing stands out first, by size, weight and contrast. The rest gets quieter. |
| **8-point grid** | Gaps of 8, 16, 24, 32, and 4 inside a group. Icons may be small, the touch area is at least 48. |
| **Four text sizes** | 24, 16, 14, 12. Weight and colour do the rest. |
| **Quiet glass** | Blur only on controls that float over a photo, video or map. |
| **Ambient light** | A glow you barely notice in dark mode, soft shadows in light mode. |

On top come thumb reach, the questions a customer asks before tapping, honest error messages, 200% text, narrow phones, motion that explains, platform habits of iPhone and Android, and a list of signs that give away a machine-made screen. The [platform notes](skills/sparow-screen/references/platforms.md) name their sources.

## Try it in a minute

The tools also run alone, without any AI:

```bash
# one colour in, a theme for six platforms out
python3 skills/sparow-tokens/scripts/tokens.py make --brand "#0F766E" --out design

# test data that breaks layouts
python3 skills/sparow-states/scripts/states.py data examples/order.json --out hard-data

# measure a page (needs Node.js with Playwright)
python3 skills/sparow-eye/scripts/eye.py web examples/old-form.html --out eye
```

```text
light: 28 pairs calculated, lowest for words 4.63:1
dark: 28 pairs calculated, lowest for words 5.38:1
Contrast: every pair passes
Written to design: tokens.json, tokens.css (also Tailwind 4), Theme.swift, Theme.kt, theme.dart, theme.ts
```

## Good to know

**Your data.** The tools read files on the machine they run on. Only `eye.py web` opens an address, the one you give it. What you paste in a chat goes to the maker of that app, as always.

**Limits.** Good numbers do not make a beautiful screen, and no tool replaces real people with a real phone. What stands out first is an estimate. The skills do not make a legal accessibility audit.

**Needs.** Python 3.8 or newer. JPG photos also need Pillow, and measuring web pages needs Node.js with Playwright.

## Tested

| What | How | Result |
| --- | --- | --- |
| Last exam | 8 new tasks nobody had seen, final version of the skills | **89.1%** of the points, 83.6% without the skills |
| Blind choice | A judge picks the screen to ship, without knowing who made it | 6 of 8 made with the skills |
| All rounds | 56 tasks | 36 times the screen with the skills, 19 times the other, 1 tie |
| Tools | 17 automatic tests, Python 3.8 and 3.13 | all pass |

**What this means for you.** A strong model already draws decent screens alone. The skills gave a steady lead of a few points, and most judges preferred the result, but not every time: in the last exam the other screen won for a waiting list and a beekeeper's log. Expect a better start, not a finished app.

The skilled screens also got the second look by a fresh agent that the skills ask for, so they took more time than the others. Tasks, scoring lists and scores came from separate AI testers, not from people. Nothing was tried on a real phone, and the Swift, Kotlin, Dart and React Native theme files were checked as text, not compiled. All rounds are in [the results](docs/results.md).

```bash
python3 -m unittest discover -s tests
```

Did a screen come out badly? [Open an issue](https://github.com/dev3434patel/sparow-app-skill/issues) with the request and a picture. Leave private details out. Want to change something yourself? Read [how to contribute](CONTRIBUTING.md).

## More from Sparow

[Sparow Work Skill](https://github.com/dev3434patel/sparow-work-skill): sixteen skills for heavy work. [Sparow Everyday Skill](https://github.com/dev3434patel/sparow-everyday-skill): ten skills for scams, contracts and refunds. [Sparow Exam Skill](https://github.com/dev3434patel/sparow-exam-skill): seven skills for Indian government exams.

## Author

[Dev Patel](https://github.com/dev3434patel). Also the maker of [SparowTyping](https://sparowtyping.com), free typing practice in English and Indian languages.

Free to use and change under the [MIT License](LICENSE).
