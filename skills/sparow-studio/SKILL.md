---
name: sparow-studio
description: Run a small design team of agents for an app - brief, three truly different directions, a blind vote, a builder, an independent critic and a gate that measures - so that a whole flow or app looks like one good studio made it. Use when the user says "design my app", "use agents for the design", "give me options", "make it award level", "redesign the whole app", or when several screens must fit together.
---

# Sparow Studio

One agent that designs, builds and praises its own work ends in the average of all apps. A studio works because different people propose, choose, build and criticise. This skill runs those roles and does not let anyone approve their own work. For a single small screen use sparow-screen alone.

If your app has no agents (or you may not start any), play the roles one after another, each starting from the files only, and say so in the end.

## 1. Brief

Read the code, the brand, the store page. Then one page, `brief.md`: who uses it and where, the three jobs people come for, the screens in the flow, what must stay, platform, and **three words the app should feel like and three it must not**. Ask the person at most three questions, only those that change the direction. Go on with your best guess if nobody answers, and mark it.

## 2. Three directions

Three agents at the same time. Each gets the brief and **a different starting point**, so that they can't meet in the middle:

- **Calm:** content fills the screen, the app nearly disappears. What can go?
- **World:** shapes, movement and colour come from the real world of the app's subject. What does it feel like in the hand?
- **Bold:** one thing is far bigger, louder or stranger than usual, and it helps the main job. What would people show a friend?

All three must answer the questions a person has before acting (see step 1 of sparow-screen); a direction is about form, never a reason to leave out facts.

Each builds **the same key screen**, in code, with real content, and says its idea in one sentence. They follow the five base rules of sparow-screen, and the brand. If two look alike, send one back.

Pictures of all three, same size:

```
python3 "<skill-folder>/scripts/studio.py" blind calm.png world.png bold.png --out vote
```

Two or three fresh agents vote with `vote/ASK.md` without knowing whose is whose, then `tally vote`. Show the person the pictures, the votes and your recommendation, and let them choose. If they are away, go on with the winner and say so. Don't mix the three: take one, and at most one detail from another.

## 3. System, then screens

From the winner make the tokens (sparow-tokens) and the few parts that repeat: top bar, main button, list row, field, sheet, empty state. Write into `rules.md` what makes this app itself in ten lines, with one "never" for each. Then builders make the screens, each with the brief, the rules and the parts, never from memory. One agent plans the states (sparow-states).

## 4. Critic and gate

For each screen: measure it (sparow-eye), then a critic who did not build it gets the brief, the rules and **only the pictures**. The critic writes `critic.json`: `{"by": "critic-1", "made_by": "builder-2", "must": ["…"], "better": ["…"]}`. In `must` goes only what a person would stumble over or what breaks the rules, each with place and repair. Praise is not needed.

```
python3 "<skill-folder>/scripts/studio.py" gate --eye eye/camera --eye eye/feed --code src/Camera.tsx --critic critic.json
```

Faults go back to the builder, then measure and look again. After three rounds stop, and show the person what stays open. Then **walk the whole flow** by tapping: what is chosen on one screen arrives on the next, and after the deed every screen knows it. Then put **all screens side by side**: same margins, same title place, same button, same voice? What does a person see when going from one to the next?

## 5. Hand over

The pictures in a row, the idea in one sentence, `tokens`, `rules.md`, the running code, what the gate says word for word, and what only a real phone and real people can show. Never say "award level" yourself.

The tool needs Python 3.8 or newer and nothing else.
