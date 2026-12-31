# dot. glance surfaces: widget contract (v1)

Use the same **intent**, not identical geometry, for a useful return to each app. A native system widget is optional and edition-specific. Existing in-app quick actions remain valuable but are not OS widgets. A source-level draft, a browser card or a successful package build alone is not a native widget acceptance result.

## Semantic contract

| State | What the surface can promise | Action on explicit tap |
| --- | --- | --- |
| Empty | Generic app identity and a useful open action; no fabricated recent item | Open the app, library or relevant task entry; no automatic mutation |
| Stale | The previous checkpoint no longer resolves, is inaccessible or is unknown | Fall back to the app/task entry; re-resolve state there |
| Ready | Generic return action such as Continue reading, Continue listening, Review, Search or Play | Resolve the current eligible local state at tap time; otherwise fall back like stale |

A static launch widget can use the same generic action in all three states. Never imply a saved session if the app cannot restore one. Widget creation, refresh, resizing and restoration must not start playback, camera, gameplay, network transfers or purchases. The user selects one primary action; optional app-opening affordances must have distinct accessible labels. Repeated taps must not create unintended duplicate operations. Do not copy an app's runtime or storage into its widget just to display content.

Default glance content is limited to app identity, generic action and optional generic status label. No title, excerpt, photo, cover, score, file path, account, personal identifier, precise progress, private text or other individual content by default. A future opt-in with an explicit data contract, lock-screen privacy handling, revocation and native tests needs separate review. A runtime snapshot is not a release-evidence manifest. Keep credentials, state records and private repository links out of public fixtures.

## Host and design

Use a native WidgetKit extension or native Android AppWidget when the owning edition has a real host/build path. Other desktop/web surfaces may provide in-app quick actions without claiming OS widgets. Respect the actual product profile, edition identity, supported OS/version and independent release schedule. Do not force a native extension into generated projects, add an account capability or change provisioning without the corresponding approval and gate. A host gap is reported as unavailable/pending rather than filled with mock UI.

Reuse registered app identity, semantic background/text/accent, localized action wording, light/dark contrast and accessible names. Adapt the compact size first, larger sizes only if useful; support platform size/content constraints, font scale/Dynamic Type, RTL, keyboard or TalkBack/VoiceOver as applicable. Use the existing [language manifest](LANGUAGES.json) and [cross-platform standard](CROSS_PLATFORM_STANDARD.md). Do not force a common pixel dimensions or identical icon placements across launchers. Limit wakeups; favor event-driven updates over polling.

## Adoption evidence (source examples, not released features)

- [sovo Android candidate](https://github.com/Somamill/sovo-android/pull/23): generic listening or library action, separate Apple and desktop paths. Source checks are not Android launcher/device proof.
- [POBUMO Android candidate](https://github.com/Somamill/POBUMO/pull/11): generic Play action in the Unity Android library host; no claim of a saved-round widget or Apple support.

Track the remaining consumer evidence in its owning repository. Source, native build, lifecycle, accessibility and localization evidence are tracked separately per actual edition and surface. An in-app surface may use an actual host runtime appropriate to its platform, but a browser pass cannot certify an Apple/Android system widget. A readiness claim requires verified evidence on the claimed host; record absent hosts and blocked checks explicitly. Native lifecycle checks include fresh install, empty/stale/ready state, tap and repeated tap, process death/reboot as appropriate, removal/re-addition, offline, font scaling and screen-reader operation. A native widget also needs inspection of the final extension/manifest and its normal launcher lifecycle.

Run:

```sh
python3 scripts/check_widgets.py
python3 -m unittest discover -s tests -p 'test_widgets.py'
python3 scripts/check_widgets.py /path/to/edition-evidence.json
```

`fixtures/widget-evidence.json` is synthetic example evidence, not a released-app inventory, and can be copied for a new consumer candidate. The strict checker verifies generic semantics, allowed fields, explicit tap, fresh-state resolution, surface/host distinctions, compact layout declaration, locale coverage against the current language manifest and evidence completeness. Candidate coverage can be partial (English fallback is required); a suite-wide verified claim requires all manifest languages. An owner-approved narrower release exception stays separately documented in its release packet, not represented as full suite coverage. It cannot verify whether the referenced app actually executes the contract; run the consumer's native/host tests and keep the receipts in that consumer's PR. Each verified check needs a generic receipt ID mapping to that recorded command/host result (no raw logs, private links or personal paths in the manifest). No mandatory runtime dependency, generated token adoption, account capability, automatic publication or version bump is created by this standard.
