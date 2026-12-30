---
name: sparow-states
description: Find and design every state of an app screen that people meet but nobody drew - first use, loading, slow, empty, one, many, long names, 200% text, error, offline, permission refused, missing photo, undo, right-to-left, tablet - and make hard test data that breaks the layout before users do. Use when the user says "what did I forget", "empty state", "error message", "loading screen", "edge cases", "it breaks with long text", or before an app goes to the store.
---

# Sparow States

A design shows one perfect moment: a good photo, a short name, a fast network. Real people spend much of their time in the other moments, and there apps lose them. This skill goes through all of them and tests the screen with ugly data.

## 1. Plan

```
python3 "<skill-folder>/scripts/states.py" plan "Camera,Feed,Post" --out states.json
```

Fill in each state for each screen: `shows` (what is on the screen), `words` (the exact words), `action` (what can be tapped). If a state can't happen, say why in `never`. For a small question ("only the empty state") do only that one, well.

What good looks like:

- **First use** is an invitation: one sentence on what will be here, one button. **Empty search** is something else: repeat the search word, offer to clear the filter.
- **Loading:** under 1 second nothing but a pressed button. Up to 10 seconds the shape of the content, at its real size, so nothing jumps. After that progress, what is going on, and a way to leave it running.
- **Error:** what happened and to which thing, the likely cause in plain words (connection lost at 60%, storage full, card expired), what is safe, what to do. "Your story is saved on this phone. We'll post it when you're online." Never a code alone, never "Oops", never blame.
- **Offline** keeps showing the old content with its age, and says what still works.
- **Permission refused:** say why the app needs it ("so the depot can see the damage"), what still works without it, and give the way to Settings. Ask at the moment of use, never at the start.
- **Wrong input:** beside the field, after the person has left it, with an example that is right. Nothing typed gets lost.
- **Done:** show it in place. A full-screen party only for things that happen once.
- **Undo** beats "Are you sure?". A question only for what can't be taken back, and its button names the deed: "Delete 12 photos".
- **Back, call, app closed:** what was typed is still there.
- **Right-to-left:** the layout is mirrored, but not photos, clocks, play buttons or numbers.

Then:

```
python3 "<skill-folder>/scripts/states.py" check states.json
```

It names the states without an answer and the empty phrases.

## 2. Break it

Take one normal answer of the server as JSON:

```
python3 "<skill-folder>/scripts/states.py" data normal.json --out hard-data
```

It makes long, German, Hindi, Arabic and blank texts, words without a space, emoji, zero, huge and negative numbers, missing pictures, no item, one item and 300 items. Show each file in the screen, take a picture, look at it. Rules for the repair:

- Names wrap to two lines, then end with an ellipsis, and the full name is one tap away. Prices, times and button words are never cut.
- A missing photo gets a calm stand-in of the same size, no broken icon.
- Zero may mean "free", "none yet" or "unknown". Say the right one.
- 300 items need a list that only draws what is visible, plus search or groups.
- If something overflows, change the layout. Smaller text is no repair.

## 3. Build

**Leave the normal screen as it is.** Its sizes, gaps and colours stay the same to the pixel; new states use the same parts. If something in it is really wrong, say so, don't change it on the side. The grey loading shapes come from the real card (same height, same gaps, one block for each thing on it), measured against it, because a 20 px difference makes the list jump. Real or sample values are not in it, not even hidden: a screen reader would read them aloud.

Build the states as real, reachable states of the screen, with a switch for tests or previews (`#Preview`, `@Preview`, a story, `?state=offline`), so that anyone can look at them. Without a switch the normal screen opens as before. The list of states and other tools for developers stay outside the app's own screen. Same grid, type and colours as the normal screen, and not one global style changed (a rule like `button{font:inherit}` already moves the normal screen: compare a picture before and after). Twelve finished states beat thirty sketched ones, so start with those that people meet every day. An empty or broken screen is still a designed one: a small drawing or icon in the app's style, a clear title, one sentence, one button, with room around them. Then check each state with these seven questions:

1. **Which thing?** Name it: the shift, the book, the amount. "Night, Thu 31, Ward 5B", not "this shift".
2. **What now?** One next step that works. Somebody was faster: show the nearest similar one. No space: the biggest things to remove, right there.
3. **Is it final?** After success say what was done, when, under which number, where to find it, whether somebody still has to agree, how to undo it, and a way on. After a failure with money: was it taken or not? What was typed stays typed.
4. **Who can help?** Every state in which the person is stuck or worried has a way to reach somebody, also "late" and "offline".
5. **Does it hold?** Tap the filters, scroll, go back: still offline, still the same notice, buttons that can't work are off and say why. Every row behaves like the first one.
6. **Can it be read?** New small words, words on dimmed parts and on photos have 4.5:1 too, and links are 48 high.
7. **Does it sit right?** The picture, map or list fills its place, no blank bands. Sticky headings and bars stay below the status bar and above the cards, nothing touches.

## 4. Fresh eyes

You know why everything is as it is, so you no longer see the faults. Give the work to someone who doesn't: a fresh agent if you can start one, otherwise a new chat, or at least a full pass in which you forget your reasons. They get only the request, the original and the running result, with this order:

> You did not make this. First write down, from the request alone, ten things a strict designer, the owner of the business and a tired user would each check here. Then open it, tap everything, scroll to every end, visit every state, and note each thing that is not a clear yes, with place and repair. Look for what is **missing** as hard as for what is wrong. Small counts too: a missing address, a label that cuts, a due date on one card but not on the next.

Repair what they find, in full, then compare with the original once more. One such round finds more than three of your own.

## Answer

Say how many states there are, how many are built, planned or can't happen; then the three that would have hurt most, with pictures. Give the words as a list for the translator.

The tool needs Python 3.8 or newer and nothing else. If you can't run code, go through the same list by hand and write the hard data yourself.
