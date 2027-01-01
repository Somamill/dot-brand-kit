# Rewarding interactions without pressure

Use with [product flow](PRODUCT_FLOW.md), [controls](CONTROLS.md) and the [cross-platform standard](CROSS_PLATFORM_STANDARD.md). Each app owns implementation, version and real acceptance. This is a generic standard, not a claim that the apps already feel rewarding.

**The reward is the task working.** Acknowledge input promptly; report a truthful pending state; give one optional confirmation only after the actual result is committed. Keep the underlying task usable and don't delay the next input for a celebration.

- Native press and selection states acknowledge touch, keyboard, pointer and assistive input. Optional tactile detents reinforce genuine discrete choices, not every keystroke, frame or scroll. Do not duplicate system haptics.
- Preserve content and position while working. Use a determinate indicator only with a real denominator, otherwise an honest indeterminate state. Distinguish pending from durable completion. Offer cancellation where safe; never invent a countdown, recovered space, saved file or achievement.
- Tie an optional small transition or haptic to a committed, explicit user action, not the tap, render or replayed callback. All results must remain clear without vibration, sound, motion or color alone. Failed/cancelled/no-op operations get static understandable state, retry or safe undo, not celebratory feedback.
- Supplemental haptics and sound must be optional and respect system settings, unsupported actuators and quiet modes. Respect Reduce Motion and e-ink; use static alternatives. Never play an extra sound over reading/media playback. Keep feedback synchronized with the task. Announce relevant status accessibly without moving focus or repeating announcements.
- No loss-framed streaks, artificial deadlines, notification spam, random purchase rewards, false accomplishments or ads/upgrade interruptions. Games can celebrate actual skill and voluntary replay with original effects; no reward attached to commercial pressure.

## Task signatures to try (verify before shipping)

| Task | Actual success boundary and satisfying state | Negative case |
| --- | --- | --- |
| Reader | Highlight persisted: show the real marked passage and subtle check state. Return to saved page. | Failed write preserves selection; no celebration for every page/scroll. |
| Player | Media actually prepared and plays at saved position; show real elapsed/chapter state. Optional supported scrub detent. | Canceled seek, stale callbacks and playback errors cannot report resumed. |
| Dictionary / learning | Latest query result arrives; saved word changes only after bookmark persistence. Explain correct/incorrect recall constructively. | Stale query cannot overwrite newer one; unknown word is an honest result, no shame or forced streak. |
| Photo editor | Reversible before/after immediately; export confirmation after file exists and opens. | Cancel/failure leaves original untouched; retry, no false saved state. |
| Video creation | Actual render progress, playable preview after file finalization; brief optional effect outside playback. | Canceled/corrupt export cannot show finished state or fake countdown. |
| Storage review | Read-only scan ends with accurate, labeled totals and review list. Recovered bytes only after authorized and verified cleanup. | Partial/denied/canceled scan clearly incomplete; no automatic deletion or invented free space. |
| Game | Valid move, combo or completed round has synchronized bounded original effects tied to actual score/state. | Invalid/canceled move earns no reward; no effect-driven input delay; pause/restart, quiet option. |

## Platform checks

| Platform | Appropriate native tools | Required verification |
| --- | --- | --- |
| SwiftUI | On supported OS versions, `sensoryFeedback` on actual committed outcome; `accessibilityReduceMotion` selects static transitions. | iPhone/iPad/Mac as supported, VoiceOver, large text, hardware absent, toggles; simulator does not prove tactile output. |
| UIKit/AppKit | `UISelectionFeedbackGenerator` for discrete selection; `UINotificationFeedbackGenerator` for task outcome; `UIAccessibility.isReduceMotionEnabled`; supported Mac trackpad alignment through `NSHapticFeedbackPerformer`. | Touch/keyboard/pointer, motion/settings changes, no duplicated system feedback, no actuator required. |
| Android/Compose | Prefer `View.performHapticFeedback(HapticFeedbackConstants...)` or appropriate supported Compose local feedback; respect system/view settings. Material 3 state/progress and static alternatives when system animations disabled. | TalkBack, font scaling, system effect settings, API/hardware availability and reduced/disabled animation. |
| Web | Native button focus/press, suitable `role=status` for non-focus-changing result messages; `prefers-reduced-motion` in CSS/JS. No vibration dependency. | Keyboard, screen reader, reduced motion, narrow layout/offline; result visible without optional effects. |

Primary references checked 1 January 2027: [Apple feedback](https://developer.apple.com/design/human-interface-guidelines/feedback/), [motion](https://developer.apple.com/design/human-interface-guidelines/motion), [playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics), [accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility), [Android haptic design](https://developer.android.com/develop/ui/views/haptics/haptics-principles), [Android View feedback](https://developer.android.com/develop/ui/views/haptics/haptic-feedback), [Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3), [W3C status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages), [W3C reduced motion](https://www.w3.org/WAI/WCAG22/Techniques/css/C39). Sources support platform choices, not claims of adoption or improved retention.

## Acceptance and evidence

1. Choose one task, current baseline, committed outcome and optional effect. Compare identical workloads/device/configuration. Measure actual input-to-acknowledgment and completion-to-feedback median/slow cases where meaningful; count incomplete tasks separately. No invented universal thresholds.
2. Test real success, no-op, failure, cancellation, delayed/duplicate callback, retry, interruption/relaunch and offline where applicable. Test settings changed mid-task, quiet/e-ink, backgrounding, no actuator. No focus drift, reader/playback interruption or effect blocking input. Localize status strings under the established language policy.
3. For the optional synthetic completion contract run `node tests/test_feedback.cjs`. Version 1 fixtures use only numbered fixture IDs and a closed allowlist of semantic events: begin, terminal, feedback, preferences. A terminal state is actual committed success/failure/cancel/no-op; each action gets one feedback record **after** matching outcome. `visual` and `accessible` mean status is perceivable and exposed semantically, not a mandatory toast or forced speech. `motion/haptic/sound` mean supplemental completion effects only. Background/quiet/off/Reduce Motion suppress appropriate extras. Non-success uses static status under this conservative contract; selection/interaction effects are outside scope. Test failures reject duplicate completion/feedback, unknown fields and non-synthetic IDs.
4. A consumer may exercise the same validator on synthetic unit-test events. Do not collect production telemetry or identifiers. Passing fixture checks does not prove actual native haptics, accessible announcements, device responsiveness or product quality. Verify native screenshots/actions separately with large text, RTL, assistive technology and actual task paths. Record exact reviewed source and measured results; remove an effect that slows or distracts.
