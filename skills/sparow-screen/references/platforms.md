# Platform notes (checked December 2026)

## iPhone and iPad (SwiftUI)

- Apple's own rule for Liquid Glass: controls and navigation yes, content no, and sparingly. `TabView`, `NavigationStack` toolbars and sheets get it by themselves. Don't put your own blur on top.
- Own floating control over a photo, iOS 26 and newer: `.glassEffect(.clear, in: .capsule)` with a dark layer of about 35% behind it if the photo can be bright; `.regular` when it holds much text. Several beside each other go into one `GlassEffectContainer`.
- Older iOS: `.background(.ultraThinMaterial, in: Capsule())` with `.environment(\.colorScheme, .dark)`.
- Solid version: `@Environment(\.accessibilityReduceTransparency)`. Calm version: `\.accessibilityReduceMotion`.
- Text styles (`.title2`, `.body`, `.subheadline`, `.caption`) instead of fixed sizes. Icons that belong to words: `@ScaledMetric`.
- Smallest touch area by Apple is 44 x 44, this skill uses 48 for both. `.frame(minWidth: 48, minHeight: 48).contentShape(Rectangle())`, because without `contentShape` the empty part does not react.
- Background to the edge with `.ignoresSafeArea()`, controls inside the safe area with `.safeAreaInset(edge: .bottom)`.
- `.sensoryFeedback(.impact, trigger: …)`, `.monospacedDigit()`, `.accessibilityLabel("…")`.

## Android (Jetpack Compose)

- Apps that target Android 16 always draw edge to edge. Pad controls with `Modifier.windowInsetsPadding(WindowInsets.safeDrawing)`, let photos and lists run behind the bars, and use `contentPadding` in lists.
- Back is predictive by default when you target 16: `onBackPressed` is not called any more, use `BackHandler` or `PredictiveBackHandler`.
- From 600 dp smallest width, orientation locks are ignored: tablets, folds and landscape need a real layout, and a short window needs to scroll.
- Compose has no backdrop blur of its own. `Modifier.blur` blurs the element itself, words included, and does nothing under Android 12. Use a library for real glass (Haze is the usual one), or a dark fill of 60 to 70% without blur. On cheap phones that is the better choice anyway.
- Touch: `Modifier.minimumInteractiveComponentSize()` gives 48 dp. Material buttons have it already.
- Sizes in `sp`, gaps in `dp`. Test at 200% text.
- `contentDescription` says what happens and changes with the state ("Like" / "Remove like"), `null` only for decoration. `LocalHapticFeedback` for touch.

## Flutter

- `BackdropFilter` blurs everything behind its clip and is costly: put `ClipRRect` around it, one for the whole bar, none in list rows. `BackdropGroup` with `BackdropFilter.grouped` shares the work between several.
- `SafeArea`, `MediaQuery.textScalerOf(context)`, `MediaQuery.disableAnimationsOf(context)`, `Semantics(label: …)`, `HapticFeedback.lightImpact()`.
- `IconButton` is 48 by default; keep `materialTapTargetSize: padded`. `FontFeature.tabularFigures()` for numbers.

## React Native

- `Pressable` with `hitSlop`, but let neighbours not overlap: a real 48 box is safer. `useSafeAreaInsets()`.
- Glass: `expo-glass-effect` on iOS 26, `expo-blur` below. On Android plan a solid fill.
- Never `allowFontScaling={false}`. `accessibilityRole`, `accessibilityLabel`, `AccessibilityInfo.isReduceMotionEnabled()`.
- Lists with `FlatList` or FlashList, animation on the UI thread (Reanimated), only transform and opacity.

## Web app

- `padding: env(safe-area-inset-bottom)` with `viewport-fit=cover`; heights in `dvh`. Inputs at 16 px or more, or iPhones zoom in.
- `backdrop-filter` plus `-webkit-backdrop-filter`, `@media (prefers-reduced-transparency: reduce)` with a solid fill, `prefers-reduced-motion`, `:focus-visible`, `touch-action: manipulation`.

## Sources

[Apple: Materials](https://developer.apple.com/design/human-interface-guidelines/materials) · [Android: accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps) · [Android 16 changes](https://developer.android.com/about/versions/16/behavior-changes-16) · [WCAG 2.2: target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
