# Test-only ads and one-time Remove Ads contract

Reviewed 1 January 2027. This is an **executable mock/reference policy**, not permission to show real advertising, configure a store, charge a customer, or ship an SDK. The default and every production build remain ad-free. The existing optional Pro proposal (#37 and inei's Pro proposal) is a separate paid-feature plan; never reuse its product IDs, charge for already-shipped free functions or imply that buying Pro is required to keep using user-owned content.

## Scope and proposed products

The [manifest](../commerce/ad-removal-manifest.json) is the machine-readable matrix. Each eligible Store variant has a uniquely scoped, scoped non-consumable Remove Ads product and one idle placement. The updated owner-approved target is **JPY 1,000 once, not a subscription**. For the six Apple products, the expected draft base price is JPY 1,000 in Japan; this public policy does not attest to account-side registration status or a live/customer-facing verified price. Play variants remain proposals at the same target only. Show only the localized store-returned price in real purchase UI. If the exact desired point is unavailable, obtain the owner's approval for a different point. Do not hardcode a live or converted price.

- sovo Android first mock pilot: one labeled banner on idle Library after a real successful import and observed playback, never during playback or on BOOX/e-ink; no title, history, file path or media metadata.
- inei Apple parallel mock: idle Library only after a genuinely completed edit/export, not a no-op, cancellation or failed save; never while viewing the camera, image, editing, export or picker.
- sovo Apple, narai, yomiba and inei Android: idle Library after the first real useful task; never on the player, study/lookup, reader, photo or export surface.
- dict: idle Settings only after a completed offline dictionary lookup; never insert ads into dictionary results, input/OCR, keyboard or saved-word review.
- aki: idle Settings after a completed useful storage review, never during scan/cleanup/removal/confirmation.
- **Yume and Shinkoiwa are permanently ad-free at the owner's direction: no provider, slot, product, or ad-removal prompt.** POBUMO is held until the installed Store identity and age/audience are verified; no SKU or slot.
- Direct-download, Portable, web, community, BOOX/e-ink and widgets always remain ad-free. Support tools, brand/data projects are not ad apps. Unverified Store identities are held, including the native direct Yomiba desktop and Aki Android preview; do not use direct-download bundle/package identifiers as a Store product without reconciliation.

The six Apple target product identities (sovo, dict, yomiba, inei, aki and narai) match the current app source identifiers. The expected draft configurations are generic policy targets; the private owner handoff keeps any actual registration/account evidence separate. No native production benefit or actual customer price is approved. Android entries remain unverified proposals; there is no new provider, product approval, paid launch or release implied. The earlier local StoreKit QA fixture amounts were synthetic; do not treat them as storefront prices and use a local 1,000 fixture for future price-point testing. Apple and Play purchases are separate storefront entitlements; an App Store universal purchase across native Apple variants requires verified Store scope. Every future publisher/ad account and payout must belong to the app owner's verified business/developer account, never an unrelated/shared developer account. This repo stores no ad network account IDs, live unit IDs, receipts, tokens, user IDs, tax/bank details or personal legal records.

## Draft registration preflight

`checkAppleDraft` independently checks the exact Apple variant, store, bundle, non-consumable SKU, native source product ID and observed Japanese draft currency/amount/status. It rejects unknown or held products, obsolete/mismatched price, and mismatched IDs. A match means only that the draft registration corresponds to the current source hypothesis; every result remains `mayEnableCommerce:false`, including with a caller-supplied benefit approval. The manifest has `benefitApproved:false` for all six draft targets. Do not sell removal of a nonexistent ad benefit. This is an offline evidence gate, not a StoreKit receipt check, product API, or new authorization. At runtime, the buyer's StoreKit `Product.displayPrice` / Billing formatted price remains authoritative; the JPY draft amount cannot be used as a displayed or checkout price. No account-specific internal record IDs, receipt, keys or bank/tax data belong here.

## Reference policy and adapter contract

Run from repository root:
```sh
node --test tests/test_ad_removal.cjs
```
[test-ad-removal.cjs](../commerce/test-ad-removal.cjs) contains pure decisions and a local fake-banner lifecycle. It does not contact a store or an ad provider. [Golden vectors](../commerce/test-ad-removal-vectors.json) are language-neutral; each app should port this gate into its owning native implementation and consume the same vectors plus real lifecycle/platform tests. The manifest and vectors are not part of the vendored design snapshot or a released SDK.

Input fields deliberately avoid personal data. Scope is `{variant,store,productId,epoch}`, where epoch is a local monotonically increasing opaque generation for account/restore changes, not an account ID. Fresh verified-free state is a current successful authoritative query for that exact store/product/epoch, not a cached absence. The caller supplies explicit mock test-store/opt-in, actual supported device, eligible foreground idle placement, completed task, no active workflow or checkout, online, approved test audience, current explicit grant and UMP-equivalent `canRequestAds:true`, entitlement and the provider's load state. Never infer audience, identity, consent or entitlement from user content.

Only explicit `mode=test` + `distribution=test_store` qualifies. A fake provider may render a clearly marked locally generated test placeholder in the allowed surface. A future separate test adapter may pass `provider=official_test` only after checking supported runtime and a verified official demo/test unit; no release product ID or real request is supplied here. The decision returns independent init/request/show/offer/restore booleans. Request only once for an eligible generation; show only after the approved test provider is initialized and its result is ready. Load failure or policy invalidation removes the banner and cancels/ignores stale callbacks. Recheck on every placement, foreground, account, network, consent, entitlement or billing change. Explicit Restore from idle Settings does not require ad consent or a completed task (so reinstall can recover paid access), and must not initiate ads or silently charge. The fake driver's generation token demonstrates duplicate-request prevention and late-result suppression.

| State | Required result |
| --- | --- |
| Fresh verified free, matching scope and all other test gates satisfied | Test-only init/request/show sequence as ready; mock Remove Ads option only with ready test banner |
| Verified paid | No banner, request, initialization or paid ad-removal prompt |
| Offline or temporary verification error after remembered verified paid | Preserve ad-free state; cached suppression is not a grant of a real purchase |
| Unknown, pending, unverified, cancelled, failure, loading/invalid scope | Ad-free; don't assume no purchase from empty or missing response |
| Verified refund/revocation | Clear same-scope remembered paid, suppress ads; only a subsequent complete fresh verified-free query may become eligible |
| Account change | Advance generation, close gate; disregard old product/account callbacks; restore fresh entitlement explicitly |
| Consent absent/denied/stale or offline/unsupported/busy/distraction/child or unknown audience | Zero initialization, requests, display and ads-removal prompts |

### Apple adapter (later; native test gate)
Use StoreKit 2 non-consumable and validate product identifier and transaction verification; inspect revocation and current entitlements, observe transaction updates, finish fulfilled verified transactions. User-initiated Restore may call `AppStore.sync()`; do not call it on every startup. Pending/unverified/error or incomplete current entitlements are not verified-free. Persist only a trusted same-scope paid suppression snapshot; don't let offline launch expose ads to a paid user. Local StoreKit fixture then sandbox/TestFlight must demonstrate purchase, restore, cancellation, pending, reinstall, account changes, refunds/revocation and offline behavior. [StoreKit current entitlements](https://developer.apple.com/documentation/storekit/transaction/currententitlements) · [AppStore.sync](https://developer.apple.com/documentation/storekit/appstore/sync%28%29)

### Google Play adapter (later; native test gate)
One-time non-consumable INAPP product, with matching product/query and purchase state, verified purchase and acknowledgment. Never consume the removal purchase; do not acknowledge PENDING/unverified or grant mock/live purchase benefits prematurely. Secure verification and refunds/revocation reconciliation are required before production. Query purchases and observe updates; acknowledge a verified fulfilled purchase per Billing requirements. Reinstall/account/connection/error transitions stay closed until verified. Use the actual billing product's localized formatted price. [Google Play Billing integration](https://developer.android.com/google/play/billing/integrate) · [Google Play payments policy](https://support.google.com/googleplay/android-developer/answer/10281818)

## Go-live gates (not authorized by this prototype)

1. Owner approval of per-app eligible placement, app/store identities, exact approved product beneficiary, and current storefront pricing. Registration in draft alone is not this approval. Verified developer agreement/business, banking/tax and publisher/payment/revenue ownership; no account mutation in this project.
2. Native store test configuration and clear disclosures, localized offer/price, restore UX, accessibility and review evidence before any production workflow. No user-owned content or free workflow gating.
3. Review SDK support and inventory/traffic, territory consent and withdrawal, ATT where applicable, age/audience restrictions, store labels and Data Safety/App Privacy disclosures on *actual* app configuration. Non-personalized ads may still involve identifiers or local storage; don't advertise zero data processing based on this mock. Do not pass photo, book, dictionary, file, listening, reading or other sensitive content to provider.
4. Real adapter integration must initialize/request only after current consent eligibility; use official test units and test devices only in explicit test build. Keep production provider/account IDs and launch flags unset. Dismiss/stop future requests on any ineligible transition; verified paid/cache stays ad-free. The default/direct builds contain no ad provider. Compare import/task completion, stability, speed, complaints, retention and revenue against the ad-free baseline with a defined sample and stop criterion.
5. Deployment only after separate approved privacy/release review and owner-authorized account configuration. Kill switch defaults off, rollback to ad-free if policy or user outcomes regress. Do not enable hosted CI or release automatically.

Primary references: [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) · [App Store Connect IAP prices](https://developer.apple.com/help/app-store-connect/manage-in-app-purchases/set-a-price-for-an-in-app-purchase/) · [Android AdMob test ads](https://developers.google.com/admob/android/test-ads) · [UMP consent and canRequestAds](https://developers.google.com/admob/android/privacy) · [iOS ad-serving modes](https://developers.google.com/admob/ios/privacy/ad-serving-modes).

## Evidence limits

Reference Node24 golden/state/lifecycle tests are executable without SDKs or model downloads. They do not demonstrate StoreKit/Billing, real publisher payment, proxy network, advertising revenue, native UI, review approval or deployment. Every app must run its golden vectors and platform-specific verification prior to further rollout. This test contract doesn't replace #37's separate optional Pro proposal.
