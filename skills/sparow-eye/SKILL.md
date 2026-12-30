---
name: sparow-eye
description: Measure a finished app screen instead of guessing - touch areas, contrast on the real pixels even over photos and glass, number of text sizes, spacing grid, blur layers, glow, cut-off text, narrow phones, 200% text, and what the eye sees first. Works on web apps, Android dumps, any screenshot, and the source code. Use when the user says "review my UI", "is this design good", "check accessibility", "why does it look off", "is it ready for the store", or after any screen was designed or changed.
---

# Sparow Eye

An AI that looks at a screenshot says "clean and modern". It does not see that the close button is 31 wide or that white words vanish on a bright sky. This tool measures those things on the running screen. You judge the rest.

## 1. Measure

Choose what you have:

```
# web app, HTML file or local address: light, dark, 320 wide and 200% text in one go
python3 "<skill-folder>/scripts/eye.py" web http://localhost:3000/camera --first "Shutter" --first "Post" --out eye

# any Android app, also Flutter and React Native
adb shell uiautomator dump /sdcard/w.xml && adb pull /sdcard/w.xml && adb exec-out screencap -p > s.png && adb shell wm density
python3 "<skill-folder>/scripts/eye.py" android w.xml --shot s.png --density 420 --out eye

# only a screenshot (iPhone, a picture from the user): you read the boxes off it, in points
python3 "<skill-folder>/scripts/eye.py" shot s.png boxes.json --out eye

# the code: text sizes, spacing, loose colours, blur, switched-off text scaling
python3 "<skill-folder>/scripts/eye.py" source src/
```

- `--first` says what must stand out first, second, third. Take it from the job of the screen, before you see the result.
- A login, a menu or an error state must be measured too. Open the state by its address, or make a small page that shows it. Below the first screen use `--scroll`.
- If the screen shows people's own photos, measure with a white, a black and a busy one. That is where glass fails.
- `web` needs Node.js with Playwright. `boxes.json`: `{"width": 393, "boxes": [{"name": "Shutter", "x": 160, "y": 700, "w": 72, "h": 72, "tap": true}, {"text": "Your story", "x": 24, "y": 60, "w": 120, "h": 24, "font": 16}]}`. Boxes read by eye are 2 to 4 off, so call values near a limit "about".

## 2. Look

Open the pictures yourself: `light.png`, `dark.png`, `narrow.png`, `text-200.png`, and `*.faults.png` with red frames. For each finding ask if it is real. A number from the tool can be wrong when words lie in a picture, in a canvas or under an animation. Drop false ones and say so.

Then judge what no tool can:

1. **Three seconds:** what is this, what can I do, what do I do first?
2. **Order:** does the tool's list of what stands out fit the job? Is anything loud that is rarely used?
3. **Groups:** can you see what belongs together with the lines taken away?
4. **Character:** would you know this app without its logo? Does anything look like a template?
5. **Words:** does each button say what happens?
6. **Glass and light:** is there a photo behind the glass? Do you notice the glow? Then it is too strong.

## 3. Answer

1. **Ready or not**, with the number of must-fix points.
2. **Must fix**, those that stop or hurt people first: can't be read, can't be tapped, can't be understood. Each with place, measured value, target, and the exact change (file and line if there is code): "Close: 31 x 31, make the box 48, keep the icon 20".
3. **What to make quieter or take away.** Usually worth more than anything added.
4. **What is good and must stay**, in one or two lines, honest.
5. What was not measured: other states, real phone, screen reader, speed.

Don't repeat forty findings that have one cause: "all 14 tool buttons are 36, change `ToolButton` once". No score out of 100, it hides what matters. Repair only if asked or if you made the screen; then measure again and show before and after.

The tool needs Python 3.8 or newer (JPG needs Pillow). If you can't run code, say that sizes and contrast are estimates from the picture, and give those first that are clearly wrong.
