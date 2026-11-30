# Android editions of dot. apps

Keep an independent Android application ID, Store listing, build number and release schedule for each edition. Use the product registry for name, icon and accent. Apply the shared [twelve-language baseline](LOCALIZATION.md) to interface and listing copy. Follow Android's system and per-app language settings and verify Arabic RTL. Keep dictionary and user content languages independent. Use Android-native navigation, focus and accessibility behavior.

## Android visual language

Use [Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3) as the Android baseline. Keep the dot. product icon, brand accent, semantic colors and interaction intent. Use Material 3 components in Compose and equivalent Android components or patterns in shared mobile code.

- Use app bars, icon buttons, switches, sheets and ripples with Android behavior. Give icon-only controls accessible names and adequate touch targets. Adapt navigation to the available width, with a navigation bar on phones and a rail where it suits tablets or foldables.
- Keep each app's own accent as the default. If the app offers Google's wallpaper-based dynamic color, make it optional and check light, dark, contrast and selected states.
- Use Material 3 Expressive shapes and motion where they clarify state or feedback. Respect reduced motion and use restrained, high-contrast effects on e-ink. Keep Liquid Glass in the Apple editions.

| Product | Port route | First acceptance milestone |
| --- | --- | --- |
| dict. | Kotlin / Compose with Kotoba Atlas | Offline lookup and saved words |
| inei. | Kotlin with CameraX and Photo Picker | Capture, edit, reopen and export while retaining the original |
| sovo. | Existing [Android edition](https://github.com/Somamill/sovo-android) | Import, listen, resume and use background media controls |
| narai. | Existing Store mobile project | Import video and subtitles, tap to look up words and save vocabulary |
| yomiba. | Existing mobile reader project | Import, read and recover position offline |
| aki. | Kotlin with scoped storage | Select files, preview changes and confirm allowed actions |

Build with pinned local tools. Run unit and instrumented tests. Check storage, permission denial, process death, offline operation and tablet/BOOX behavior where applicable. Keep Apple and Android integrations independent and verify sync before claiming it. Leave GitHub Actions off.

Before release, review the required Play fields, privacy URLs, Data Safety, permissions, content rating, localized screenshots and current target API requirements. Use a [signed AAB and Play App Signing](https://developer.android.com/studio/publish/app-signing) and check the account's [production access requirements](https://support.google.com/googleplay/android-developer/answer/14151465). Use [mac-development-tools](https://github.com/Somamill/mac-development-tools/blob/main/ANDROID_RELEASE.md) for background signing.
