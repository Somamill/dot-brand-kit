# dot. suite roadmap

Updated 1 January 2027. This is the shared delivery order. Each app keeps its own release schedule, issue tracker and testing evidence. Start with the app's `PRODUCT_FLOW.md` and the [cross-platform standard](CROSS_PLATFORM_STANDARD.md). Link work back to this roadmap in the implementing pull request.

## Now — improve the first useful task

| App | Current status or next deliverable | Evidence still needed |
| --- | --- | --- |
| **inei.** | A synthetic batch recovered after relaunch on iPhone 14. All six simulator PhotoKit tests passed, including draft recovery after an external edit. | On hardware, compare preview and export, revert to the original and repeat with an iCloud-only photo. Measure cold preview and peak memory for a still and a RAW. |
| **sovo.** | A fresh process resumed the imported M4B in chapter two on iPhone 14. The stale-selection regression also passed on Mac Catalyst. | Check lock-screen controls and cloud retries on Apple, then run the Android playback and idle-wakeup checks. Compare Apple save cost for 100 and 1,000 books. |
| **narai.** | Reconcile the sample-scene and offline study candidate. | Play the café clip offline, save a word, seek during lookup and resume at the correct cue. Repeat after an interrupted Android pack download. |
| **yomiba.** | Preserve the reader’s place through reflow, backgrounding and a deliberate rewind. | Reopen at the same passage and highlight on Apple. Repeat with the Android/BOOX candidate after sleep and restored file access. |
| **dict.** | All 10 Atlas contract tests passed on iPhone 14 and Mac. Offline lookup survived an interrupted transfer, and a retry installed the requested language pack. | Check fallback and history through the download UI and on the Android candidate. Measure iPhone disk writes during lookup and idle. |
| **aki.** | Make the cleanup preview and its receipt agree about what happened. | Scan a disposable tree with an inaccessible folder and a moved file. Compare time to first result and cancellation. Verify each selected item and measured free-space change. |

Close verified localization and accessibility gaps as part of these tasks. Start with the shipped editions and high-use paths. Verify the twelve-language baseline, Arabic RTL, large text and screen readers. Keep Apple and Android UI native. Run tests locally and keep GitHub Actions off.

### Shared dictionary data

Kotoba Atlas supplies data to multiple apps. Before adopting a new pack, reproduce the reported German and English glosses in the downloadable artifact and check an actual consumer lookup. Track compressed and installed size alongside cold lookup time. [Atlas development roadmap](https://github.com/Somamill/kotoba-atlas#development-roadmap)

## Next — one purchase pilot and one test-only ads foundation

The [shared test ad-removal contract](TEST_AD_REMOVAL.md) provides executable policy, mock lifecycle and golden vectors for proposed Store variants. Candidate implementation can proceed in separate app test drafts, with the sovo Android and inei Apple pilots first. The owner-approved one-time removal target is now JPY 1,000 per suitable app. The six Apple product hypotheses have an expected Japan draft configuration; cross-check actual private registration evidence and source identity through the shared gate, without displaying or hardcoding the target as a storefront price. Actual localized customer price, delivered benefit and production readiness remain separate. **Yume and Shinkoiwa stay ad-free with no removal product.** POBUMO is held pending verified installed Store identity and age/audience eligibility. Direct, portable, web and BOOX remain ad-free. None of these plans authorizes real SDKs, publisher IDs, live products, payments, accounts or release.

### inei. Pro on Apple

Build new user-authored editing recipes and reusable export profiles. Preserve existing capture, presets, batch editing and export. Show the paid value after a useful free edit or when the user chooses a paid feature. Use the [existing StoreKit proposal](https://github.com/Somamill/inei/pull/12) as a starting point. Keep price provisional. Test verified entitlements, pending and cancelled purchases, restore, offline use and revocation. Check the Paid Apps Agreement, banking and tax status before configuring live products.

### sovo. Android ad placement and permanent removal

Implement the first experiment in a **test-only configuration** of sovo. Android. Use one clearly labelled banner on the library overview after the user has completed an import and played a book. Keep it out of onboarding, reading and listening, player controls, notifications, widgets, offline sessions and the BOOX experience. Start with a fake provider for UI tests, then verify the real integration using official test units. Keep default builds and the existing direct-download APK ad-free. Route production only through a separately approved Google Play build.

- Build a single gate before any ad SDK initialization or request. Include distribution track, placement, network availability, current consent, supported device and entitlement state. Start closed. Leave unknown entitlement, denied or unavailable consent, failed load and offline states ad-free. Recheck eligibility after account changes, restore, or consent changes. Do not send book titles, file paths or listening history to the ad provider.
- If the pilot advances to production, offer a separate permanent **Remove Ads** one-time product using Google Play Billing in the Play edition. Use a verified, acknowledged durable entitlement. Test reinstall, account changes, offline use, pending or cancelled checkout and refunds. Remove the banner and stop ad requests after purchase, including on subsequent launches. An Apple edition would need its own StoreKit non-consumable and review.
- Use contextual delivery where supported and comply with the provider's privacy and consent rules. Review actual SDK traffic, disclosures, age rating and store rules before enabling production. Audience classification and consent review come before production IDs. Provide an immediate off switch and a rollback plan.
- Before widening the pilot, compare the ad-free and ads experiences for import-to-play success, resumes, retention, complaints, crashes, speed and net revenue. Write the sample size, minimum useful revenue and acceptable regression limits before collecting data. At an illustrative $0.50 per thousand served impressions, 20,000 monthly impressions yield $10 before costs. Use observed economics and user outcomes for a launch or stop decision.

## Later — expand proven features

- Roll out Pro to another app only after the inei. funnel shows users understand the value and purchase, refund and support outcomes are acceptable. For the study apps, test voluntary recall from saved words and measure delayed recall. For readers and players, improve resume and useful library tools.
- Start cross-platform data work with a narrow, user-owned record such as reading or listening position, saved words or presets. Follow the Brand Kit rules for both sign-in options, iCloud and Google Drive. Demonstrate backup, restore, conflict recovery and portable export before promising live Apple–Android sync.
- Keep subscriptions for a distinct service that delivers ongoing value. Consider an ads rollout to another app only if the pilot shows a viable result with user experience intact.

## Current dependencies

The [commerce playbook proposal](https://github.com/Somamill/dot-brand-kit/pull/37), [inei. StoreKit planning PR](https://github.com/Somamill/inei/pull/12) and [sovo. Android App Bundle PR](https://github.com/Somamill/sovo-android/pull/2) are starting points. Check their current status and reconcile them with main before implementation. This roadmap records sequencing. Production monetization, pricing and store submissions are separate release work.

[Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) · [Google Play monetization policy](https://support.google.com/googleplay/android-developer/answer/18265346) · [AdMob Android test ads](https://developers.google.com/admob/android/test-ads) · [AdMob consent](https://developers.google.com/admob/android/privacy)
