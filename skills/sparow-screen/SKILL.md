---
name: sparow-screen
description: Design and build one excellent mobile app screen (or improve an ugly one) with clear order of attention, 8-point grid, four text sizes, thumb reach, quiet glass and light, and one idea of its own. Use when the user says "design this screen", "make my app look premium", "it looks like AI made it", "redesign", "improve this UI", "camera screen, feed, onboarding, checkout, profile", or sends a screenshot of an app. For SwiftUI, Compose, Flutter, React Native and web apps.
---

# Sparow Screen

People give a screen three seconds. In that time they see one thing, understand one thing, and do one thing. Design those three, then keep everything else quiet. Most weak screens don't lack effects. They have six things that shout.

If there is code or a screenshot, look at it first. List every feature on it, and keep each one **visible**: a control that moved behind an invisible tap is a lost feature. Keep what works, above all the brand colour, the full name, the navigation and the words people know. Mere styling may go: gradient headers, CAPITALS, "!!!", emoji. What they tried to say gets its rank from size and place instead, so the urgent notice still looks different from a party invitation. Asked only for a part (dark mode, one state, one button)? Then the rest stays exactly as it was, to the pixel: dark mode changes colours, not sizes, gaps or positions.

## 1. Decide before you draw

Write six lines and show them:

1. **Job:** what does the person want here, in which situation (one hand, sun, hurry)? Which parts does everybody expect on this kind of screen (a story camera: close, flash, flip, gallery, a mode switch that shows the mode; a checkout: items, address, time, total, way to pay)? Quiet is good, missing is not.
2. **Questions:** the three to five things the person wants to know before they act (whose is it, how far, until when, what does it cost, can I still say no?), and what they may want instead. Find them by playing the phone call with this business, or the talk with an expert of this subject: what would **they** ask first (which kind of bike, which size, any allergy, how many?), and what would the customer ask (when is it ready, where are you, what if I'm late, is it free?). Write down both sides, ten lines. Each line gets a place on the screen, or a reason why not. An app with several parts also needs its navigation.
3. **First, second, third:** the order in which the eye must land. The first is content or the main action, never a toolbar. The answer to the main question (how long, how much, until when) gets its own line in the biggest size, never a grey half-sentence below a title. On a camera: the photo, the shutter, then the rest.
4. **Quiet list:** decoration goes, information stays. For each other thing: smaller, greyer or behind one visible tap. A quiet screen that leaves the person guessing loses against a fuller one that is in order.
5. **Idea:** the one thing only this app would do, taken from its own world (its objects, movements, sounds, words). A recipe app may let the steps hang like tickets in a kitchen. One idea, in one place, with a use. The other 90% stays calm.
6. **Not:** which first idea did you drop because any app could have it?

## 2. The five base rules

1. **Order.** First is about twice as strong as second: by size, then weight, then contrast, then space around it. Colour last. One filled button a screen. If you squint and two things compete, make one quieter, don't make the other louder.
2. **Grid.** Gaps and sizes 8, 16, 24, 32; 4 only inside a group. Space inside a group is half the space between groups, so nobody needs lines or boxes to see what belongs together. Touch areas are at least 48 x 48, with a small icon in the middle and 8 between two of them, also between two rows of chips; only a tab bar or one segmented control may touch. Sheet handles, map pins, days in a calendar and text links count too.
3. **Type.** Four sizes: 24, 16, 14, 12. Rank by weight (400, 600) and `text-soft`. Numbers that change or stand below each other get equal-width digits. Lines of text stay under 65 characters, and long text is never centred.
4. **Glass.** Only controls that float over a photo, video or map: blur 12 to 24, a fill dark enough for white words on a white photo, an edge line of 1 at 15 to 20%. One bar holds several tools instead of six bubbles. Never on cards, lists or behind long text. The system's own bars are the exception: leave them as the system draws them. Always a solid version for people who switch transparency off.
5. **Light.** Dark mode: one wide glow of the photo's or brand's colour behind the main thing, 8 to 12%. If you notice it, it is too strong. Light mode: soft shadows instead, under 10%, never coloured.

## 3. What professionals add

- **Thumb:** main action in the lower third, dangerous and rare things out of easy reach. Nothing under the status bar, the home bar or the keyboard: 48 to 56 free at the top and 34 at the bottom, also in a mock-up (`max(env(safe-area-inset-top), 52px)`).
- **Answer at once:** each touch shows something within 100 ms (press state, light haptic). Save first and offer undo, instead of asking "are you sure?". Where a wrong tap does harm (medicine, money, deleting for others), make it hard to do by accident. Times, dates and prices follow the person's region.
- **Motion explains:** things come from where they were touched and go back there. 120 to 360 ms, only position, scale and opacity, off when the person wants less motion.
- **Real content:** real names, a long one, an ugly photo, a price with six digits. Never "Lorem", "John Doe", "Sample Street" or 98XXXXXX10, and no invented numbers, reviews or logos as if they were true.
- **Words:** buttons say what happens ("Post story", not "OK"). Icons without a word only where everybody knows them; each has a name for screen readers.
- **First screenful:** what the person needs for the decision is visible without scrolling. If four tall rows push the address or the total away, make the rows tighter (56 to 72 with a small picture), not the text smaller. Nothing is cut in half by the lower edge without looking like it goes on; no lonely leftover in a last row.
- **Rich in one place:** calm must not mean empty. Spend care on one thing you can see: a typeface with character for the title, one confident area in the brand colour with neutrals of the same warmth, a drawing that is really well made. Crude shapes look cheaper than none.
- **Right facts:** use what experts of the subject would look for (for a grower: species, stage, day, humidity), in believable numbers.
- **What can't be chosen stays visible,** switched off and with its reason beside it ("needs 2 days", "full"). A date that is simply missing looks like a fault. None left, few left and yours each look different, not only read differently.
- **Lines you must see:** the edge of a field, an empty checkbox or a switch has 3:1. Pale beige circles are the usual mistake.
- **Not by colour alone:** selected, wrong and done also have a shape, icon or word.
- **Own rhythm:** lists, one big picture, a wide strip, white space. Not card under card under card with the same corner.
- **Platform:** iPhone and Android differ in back, sheets, switches and bars. Read [the platform notes](references/platforms.md) for the one you build.

**Signs of a machine, take them out:** signs and letters like ✕ ✓ 👍 used as icons, violet-to-blue blends, glowing cards, emoji as icons, a coloured stripe on the left of a card, a pill above every title, three equal cards, everything in the middle, the same radius on all things, grey words on colour, "Elevate your…".

## 4. Build

Use the project's framework, parts and theme (in Compose `MaterialTheme.colorScheme` and `typography`, in SwiftUI text styles and asset colours), and change them there, not with constants beside them. No theme? Make one with sparow-tokens, or a short list of values in one place. No value typed twice. Build normal, loading, empty and error at least; sparow-states has the full list. Light and dark both.

## 5. Walk through it

Before the picture, use it as the person would, start to end, on the running screen:

- **Every control does something true.** Tabs, chips and links work or are not there. What is chosen here is still chosen on the next screen. After the deed the screen shows it: the button changes, the count changes, the lane is mine.
- **The rules of the business stand where they matter:** until when can I change it, what happens to money already paid, closed days, delivery cost, the sum as a calculation (31 tiffins x ₹90), what I save. If you don't know the rule, take the usual one, and list it in your answer as "please confirm". Such notes never stand on the customer's screen.
- **Before the main button stands what is being agreed:** the chosen things by name, the total and what can still change it, when and where it happens, when it is ready, and how to get out of it. Also on the first view, in one or two lines.
- **Warnings travel:** a problem with a thing (weight lost, card expired, almost full) shows wherever that thing can be picked, not only on its own page.
- **Things with rank have a scale:** critical, today, planned. Each level has its own word and look, not only one "urgent".
- **Forms:** every needed field is checked, the message stands at the field, nothing can be sent empty or twice.
- **The worst phone:** 320 wide, text at 200%, keyboard open, landscape. Pinned bars must not eat the field; words don't break in the middle.
- **Charts and bars** have a named band, some values or dates at the axis, and a scale that is true for the next, bigger value too.

Then write down the eight things that a strict senior designer **and** the owner of this business would check in exactly this case. Check each one by tapping and on the picture. Repair every one that is not a clear yes.

## 6. Look, then measure

Run it and **look at the picture**, at full size and squinted. Then measure with sparow-eye if it is there:

```
python3 "<sparow-eye>/scripts/eye.py" web page.html --first "Shutter" --out eye
```

Put your picture beside the best app you know in this field and say what theirs has that yours lacks. Repair, look again. Two rounds are normal. A screen that passes the tool can still be dull, so spend the last round on the picture, not on the numbers: would a stranger choose it over the best app in this field? What is the one part they would remember?

## 7. Fresh eyes

You know why everything is as it is, so you no longer see the faults. Give the work to someone who doesn't: a fresh agent if you can start one, otherwise a new chat, or at least a full pass in which you forget your reasons. They get only the request, the original and the running result, with this order:

> You did not make this. First write down, from the request alone, ten things a strict designer, the owner of the business and a tired user would each check here. Then open it, tap everything, scroll to every end, and note each thing that is not a clear yes, with place and repair. Look for what is **missing** as hard as for what is wrong. Small counts too: a missing address, a label that cuts, a due date on one card but not on the next.

Repair what they find, in full, then compare with the original once more. One such round finds more than three of your own.

Give the person: the picture, the six lines, what you changed and why (old against new when it was a redesign), and what still needs a real phone. If you could not run it, say "not seen on a screen".
