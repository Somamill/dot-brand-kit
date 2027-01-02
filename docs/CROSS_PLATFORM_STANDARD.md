# dot. Apple and Android product standard

Approved direction for future work. Applies to registered dot. products on every platform they ship, including the separate sovo. Android repository. Keep each product's current platform scope and independent release schedule. Use this standard for new platform ports and when adding or changing the capabilities below. A platform edition may be called complete only when its required capabilities have passed the release checks. Track gaps explicitly in the product's release packet.

## Shared design and workflows

- Share each app's icon, accent, semantic tokens, terminology and interaction intent. Match the meaning and behavior of import, search, close, selected, undo and offline/error states. Maintain equivalent primary workflows where the platform supports them. Document platform capability differences in Settings and store copy where they affect users.
- Use Apple Human Interface Guidelines and native controls on iPhone, iPad and Mac. Use Material 3 and native Android interactions on phones, tablets and foldables. Adapt navigation, layouts and input for window size, touch, keyboard and pointer. The platform owns gestures, back behavior, system permissions and reduced-motion behavior. Exercise e-ink layouts on supported BOOX devices.
- Use intuitive icon controls with localized accessible names. Keep essential labels for ambiguous actions. Prove the task can be completed with VoiceOver or TalkBack and keyboard where applicable. Test Dynamic Type or Android font scaling, focus order, screen-reader announcements, reduced motion and light/dark contrast. For dot. use at least 44 × 44 pt Apple touch targets and 48 × 48 dp on Android. Aim for WCAG AA contrast of 4.5:1 for normal text and 3:1 for large text and meaningful UI graphics. Never encode state by color alone.
- Follow [the shared language manifest](LANGUAGES.json) for interface and storefronts. Respect system and supported per-app language choices. Check Arabic RTL, text expansion, plurals, dates and numbers, error messages and accessibility labels. Preserve user content, media, learning languages and dictionary definitions independently of interface language.

[Apple accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) · [Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3) · [Android app quality](https://developer.android.com/develop/adaptive-apps/quality-guidelines/core-app-quality) · [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

Use the shared [Home and Library re-selection rule](ROOT_NAVIGATION.md) across platforms.

For native widgets and in-app return shortcuts, use the [v1 glance surface contract](WIDGET_CONTRACT.md). Treat widget availability and verification per owning edition; do not equate browser or in-app cards with native OS widgets.

## Account sign-in

- Offer **Sign in with Apple and Sign in with Google** on each supported Apple and Android edition as part of the standard account experience. Preserve local tasks and existing data when a user skips account setup, cancels authentication, signs out or loses network access. Show sign-in when users choose a connected feature. Do not add identity collection for features that have no account need.
- Use native Apple authorization on Apple platforms, Google Sign-In for iOS and macOS, and Credential Manager with Sign in with Google on Android. For Sign in with Apple on Android, use Apple's web authorization with a registered Services ID and HTTPS return URL, then hand control back to the app. Use system authorization surfaces and official provider branding. Verify Android behavior with and without Google Play services where those devices are supported. Use a provider-supported browser flow when feasible and keep local use available.
- Treat identity, cloud-storage access and purchases as separate permissions. Use the provider's verified issuer and subject to associate accounts. Require explicit confirmation and fresh authentication before linking or unlinking providers. Handle Apple private relay and never combine accounts by email alone. Validate tokens and callbacks using provider guidance, including state and nonce where required. Store session credentials in platform-protected storage. Keep OAuth client secrets, Apple private keys and service credentials on approved protected infrastructure, away from the app, GitHub and logs.
- Provide sign-out, export of user-owned data and account deletion for an app that creates accounts. Apple requires an in-app deletion option. Google Play requires a path inside the app and an external web route for in-scope apps. Remove associated data as required, revoke provider tokens where applicable, and explain any legitimate retention and what happens to cloud copies and separately billed purchases. Verify App Review guideline 4.8, data minimization, and current approval requirements before release.

[Apple review guidelines](https://developer.apple.com/app-store/review/guidelines/) · [Apple web authorization](https://developer.apple.com/help/account/capabilities/configure-sign-in-with-apple-for-the-web) · [Google on Apple platforms](https://developers.google.com/identity/sign-in/ios/sign-in) · [Android Credential Manager](https://developer.android.com/identity/sign-in/credential-manager-siwg) · [Apple account deletion](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion/) · [Google Play account deletion](https://support.google.com/googleplay/android-developer/answer/13327111)

## Cloud sync and recovery

- **Apple editions:** integrate iCloud using the appropriate private CloudKit or iCloud document storage. Enable sync by default when iCloud is available and permitted. Include a clear status and switch. Preserve local use when a device lacks iCloud access, has sync disabled or has an exhausted quota.
- **Android editions:** integrate Google Drive for private app-data recovery and the app's supported connected data. Enable the configured sync or backup after the user authorizes it. Use the narrow Drive app-data scope where feasible. Ask for Drive access when the user chooses the feature. Keep Google account login separate from Drive authorization. Use the platform picker for files users explicitly choose to import or export and request only the necessary access.
- At minimum, identify portable app settings and user-created records. Define what each adapter syncs, what is backup-only, what can be exported and what stays local. Leave full media originals out of automatic sync until they have explicit opt-in, supported file rights, quota and retention handling. Require versioned schemas, durable offline changes, retries, safe migration, per-account separation, clear conflict rules and recoverable deletes for data that syncs.
- Support an interoperable, documented export/import path for owned data across Apple and Android. iCloud and Drive are separate stores. Claim live Apple–Android sync only after the product has an approved common backend or verified adapter interoperability and has passed cross-platform round-trip, offline and conflict tests. An Apple or Google sign-in does not by itself grant access to that provider's storage.

[CloudKit](https://developer.apple.com/documentation/cloudkit) · [Google Drive private app data](https://developers.google.com/workspace/drive/api/guides/appdata)

## Release checks

| Area | Minimum evidence |
| --- | --- |
| Core workflows | First-run and returning-user tasks pass locally on each advertised platform. Verify reset, offline mode, restart and upgrade from a prior app build. |
| Accessibility and localization | Native screen readers, large text, RTL, high contrast and keyboard pass on representative routes. Verify Store language coverage against the shared manifest. |
| Identity | Apple and Google success, cancellation, errors, provider link/unlink, sign-out, account switches and deletion on each supported edition. Keep existing local data intact, and prevent one account from seeing another's private data. |
| Data | Verify two-device sync or backup/restore as applicable, revocation, storage limits, interrupted writes, migration, duplicate/conflict handling and cross-platform export/import. Document the supported data types. |
| Reliability | Exercise low memory, interrupted background work and permission denial. Track crashes, Android ANRs and failures in core tasks. Use project performance budgets and compare with the last version on representative hardware. |
| Privacy and trust | Match privacy URLs and store disclosures to the shipped build and SDK behavior. Complete App Privacy, Data Safety, ratings and review access where required. Explain optional permissions in context. |
| Rollout | Use TestFlight and Play testing tracks for release candidates. Monitor crash rate, first completed task, retention and support feedback with data minimization. Use phased/staged rollout where available and document how to halt a bad rollout. Keep GitHub Actions off. |

In the release packet, give each platform and row a status of **verified**, **missing** or **not applicable**, with a check result or a specific scope reason. Missing required evidence blocks a readiness claim. Use honest copy on store listings and in the app. This policy does not activate account services, migrate production data, change app reviews or authorize publication.
