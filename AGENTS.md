## Suite roadmap

Use the [suite roadmap](docs/ROADMAP.md) to sequence app improvements, paid features and the test-only ads pilot. Check the relevant app's `PRODUCT_FLOW.md` and current pull requests before implementation.

## Product flow and retention

Use the [product flow, character and retention guide](docs/PRODUCT_FLOW.md) for onboarding, repeat use, distinctive interactions and upgrade placement.

## Cross-platform product requirements

Use the [Apple and Android product standard](docs/CROSS_PLATFORM_STANDARD.md) for platform ports and changes to design, identity, localization, accessibility and sync.

<!-- required-agent-tools:start -->
## Required design and video tools

Read `.agent-tools/policy.md` for UI or video work. Use **Impeccable** and **Hallmark** for UI design and review, and **Hyperframes** for video creation. If missing, run `python3 .agent-tools/setup.py` (add `--browser` for rendered Hallmark checks). Tools install globally for Codex; app runtime dependencies stay separate. Invoke checks through `.agent-tools/run.py`. Respect existing project design rules; dot. apps use the shared brand kit. Report checks actually run and any limitations.
<!-- required-agent-tools:end -->

## Shared standards and agent changes

Read `docs/MULTI_REPO.md` before changes spanning dot. apps. Keep app versions, repositories and Store/community targets independent. Validate kit changes with `python3 scripts/build.py` and `python3 kit/check.py`; review generated diffs. Use exact reviewed source commits, linked consumer PRs and honest local test evidence. GitHub Actions and automatic distribution remain disabled under owner instruction; do not reactivate without renewed explicit approval. No credentials, personal media or invented CI results.

For App Store presentation, metadata or release work, read `docs/APP_STORE_PLAYBOOK.md`. Keep Apple requirements distinct from our creative targets, require real Store-build evidence, and verify current platform eligibility. Changes to this policy need linked consumer adoption PRs; no Actions, paid campaigns or Apple publication is implied.

<!-- connected-requirements:start -->
## Connected agent requirements and project design ownership

Before work, run `python3 .agent-tools/run.py requirements`; if approved shared requirements changed, run it with `--update`, review and commit the managed diff. Read `.agent-tools/requirements/AGENT_DEVELOPMENT.md`, `TOOL_CATALOG.md` and `.agent-tools/PROJECT_CONTEXT.md`, then the applicable local design/native/Store instructions. The updater downloads documentation/data only and preserves local edits. Mac Development Tools owns the independent local validation service.

Agents working on this repo maintain PROJECT_CONTEXT.md and the actual design sources in the same PR when behavior, UI, tools, localization or acceptance constraints change. Before screen control, run a task-relevant programmatic check, then use the next practical route to complete the work. Follow the background-check procedure in AGENT_DEVELOPMENT.md. Use the strongest relevant compatible background tools, install/configure missing official tools when needed, exploit local hardware where useful, and verify actual output/quality. Do not run every tool unnecessarily or replace native/visual validation with a browser/compile check.

UI/release work must read `LOCALIZATION.md` and `LANGUAGES.json`: future system/per-app language defaults and twelve-language coverage are release requirements, not proof of implementation. Dictionary/media/learning content is separate. Store work also reads `APP_STORE_PLAYBOOK.md` and `TREND_RESEARCH.md`: refresh current cross-category/financial-vs-popularity evidence and keywords, and inspect continuous feature-card seams/standalone readability where used. Missing required coverage/evidence must be reported, not silently waived. Preserve existing owner authorization, privacy, project identity and Actions-off policy.
<!-- connected-requirements:end -->

## Membership and versioned foundations

Edit product profiles under `products/` and regenerate with `python3 scripts/foundation.py`. Verify with `python3 scripts/foundation.py --check`, the existing kit checks and a Swift package build when Swift components change. Keep feature behavior in its owning app and confirm membership at its directory scope. Technical tooling is owned by Somamill/mac-development-tools.


## Keep the tool journal in step

After an approved shared-requirements or tool-map update, refresh the public
dot-agent-toolsuite journal through its documented kit-sync and safe-publication
commands. Record observed tool outcomes through the supported wrapper or explicit
allowlisted receipt path. Never upload raw logs, arguments, credentials, private
code or personal paths. Report pending publication or missing instrumentation.
No Actions workflow, webhook, additional credential scope or poller is authorized.

## Product-engine backlog and agent handoff

For planned improvements, read [the detailed engine roadmap](docs/PRODUCT_ENGINE_ROADMAP.md) and [LLM implementation handoff](docs/LLM_PRODUCT_HANDOFF.md). They supplement existing requirements; do not treat proposals as shipped behavior or release authorization.

## Premium interface acceptance

For app UI work read [Premium interface art direction](docs/PREMIUM_INTERFACE_ART_DIRECTION.md) and [concept studies](docs/PREMIUM_UI_CONCEPTS.html); concepts are not released screenshots. Implement native actual screens and retain explicit gates before claiming a finished design.
