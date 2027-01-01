# CHANGELOG

<!-- version list -->

## v1.43.2 (2027-01-01)

### Bug Fixes

- **chat**: Support named tool choice and longer provider deadlines (#565)
  ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

- **chat**: Support named tool choices ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

- **runtime**: Allow longer local inference requests
  ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

### Chores

- Refresh lockfile for mypy constraint ([#567](https://github.com/trussiumhq/trussium/pull/567),
  [`4a34232`](https://github.com/trussiumhq/trussium/commit/4a34232377a6dd3e1a20e67158978db50f73dfe5))

- **deps**: Bump actions/download-artifact from 4 to 8
  ([#563](https://github.com/trussiumhq/trussium/pull/563),
  [`babaeb9`](https://github.com/trussiumhq/trussium/commit/babaeb9a4a089739d618f8b2eb95502c8a5d893d))

- **deps-dev**: Update mypy requirement ([#567](https://github.com/trussiumhq/trussium/pull/567),
  [`4a34232`](https://github.com/trussiumhq/trussium/commit/4a34232377a6dd3e1a20e67158978db50f73dfe5))

- **deps-dev**: Update mypy requirement from <2.4.2,>=1.17.0 to >=1.17.0,<2.5.1
  ([#567](https://github.com/trussiumhq/trussium/pull/567),
  [`4a34232`](https://github.com/trussiumhq/trussium/commit/4a34232377a6dd3e1a20e67158978db50f73dfe5))

### Code Style

- Apply formatter output ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

- Fix Runtime quality checks ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

### Documentation

- Align fleet discovery roadmap and ADR ([#562](https://github.com/trussiumhq/trussium/pull/562),
  [`cf61b6c`](https://github.com/trussiumhq/trussium/commit/cf61b6c052121016bf0f2e306809417dded3a6b7))

### Testing

- **chat**: Use typed named tool choice ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))

- **openai**: Use typed tool choice request
  ([#566](https://github.com/trussiumhq/trussium/pull/566),
  [`b8bcee2`](https://github.com/trussiumhq/trussium/commit/b8bcee22cf204a591eaedc1520b49bab33a8d07a))


## v1.43.1 (2026-12-17)

### Bug Fixes

- **ci**: Annotate pytest provider fixtures
  ([#560](https://github.com/trussiumhq/trussium/pull/560),
  [`49cd45e`](https://github.com/trussiumhq/trussium/commit/49cd45e788257f179bd39acc8e6c82e3a09fda4f))

### Documentation

- **architecture**: Record local-link fleet discovery
  ([#560](https://github.com/trussiumhq/trussium/pull/560),
  [`49cd45e`](https://github.com/trussiumhq/trussium/commit/49cd45e788257f179bd39acc8e6c82e3a09fda4f))


## v1.43.0 (2026-12-16)

### Documentation

- Update ROADMAP.md with Fleet Control, Adaptive Routing, and Observability
  ([#556](https://github.com/trussiumhq/trussium/pull/556),
  [`73d2dd5`](https://github.com/trussiumhq/trussium/commit/73d2dd5cb92ed998bee826fd25875ea9bd3ee823))

### Features

- Add trussium provider list/install/uninstall CLI commands
  ([#558](https://github.com/trussiumhq/trussium/pull/558),
  [`16a8419`](https://github.com/trussiumhq/trussium/commit/16a841997394f40c2f9b826b84cc3a76d0ff6384))


## v1.42.0 (2026-12-16)

### Features

- Add FleetRegistry, load-aware node selection, and AdaptiveModelRouter
  ([#554](https://github.com/trussiumhq/trussium/pull/554),
  [`44d16c0`](https://github.com/trussiumhq/trussium/commit/44d16c02e377197adcf6069de2ece56b72dadecd))

### Testing

- **runtime**: Cover usage export auth retries
  ([#551](https://github.com/trussiumhq/trussium/pull/551),
  [`fbe8456`](https://github.com/trussiumhq/trussium/commit/fbe84560de227aba90f77a0c0e80f98f112a5aa8))


## v1.41.0 (2026-12-16)

### Bug Fixes

- **runtime**: Satisfy strict usage export checks
  ([#550](https://github.com/trussiumhq/trussium/pull/550),
  [`2db5a8f`](https://github.com/trussiumhq/trussium/commit/2db5a8fe726a2cbf687093e648005275cfe8ecf2))

- **runtime**: Secure usage export endpoint config
  ([#550](https://github.com/trussiumhq/trussium/pull/550),
  [`2db5a8f`](https://github.com/trussiumhq/trussium/commit/2db5a8fe726a2cbf687093e648005275cfe8ecf2))

### Features

- **runtime**: Export usage through durable outbox
  ([#550](https://github.com/trussiumhq/trussium/pull/550),
  [`2db5a8f`](https://github.com/trussiumhq/trussium/commit/2db5a8fe726a2cbf687093e648005275cfe8ecf2))


## v1.40.0 (2026-12-16)

### Features

- Track token usage provenance ([#543](https://github.com/trussiumhq/trussium/pull/543),
  [`a9f6d83`](https://github.com/trussiumhq/trussium/commit/a9f6d83be072def23198b88d0d65baa4b2957b27))

### Testing

- Assert Ollama usage provenance ([#543](https://github.com/trussiumhq/trussium/pull/543),
  [`a9f6d83`](https://github.com/trussiumhq/trussium/commit/a9f6d83be072def23198b88d0d65baa4b2957b27))

- Cover usage provenance in runtime stream ([#543](https://github.com/trussiumhq/trussium/pull/543),
  [`a9f6d83`](https://github.com/trussiumhq/trussium/commit/a9f6d83be072def23198b88d0d65baa4b2957b27))


## v1.39.3 (2026-12-16)

### Bug Fixes

- Account for streamed usage accurately ([#548](https://github.com/trussiumhq/trussium/pull/548),
  [`527962e`](https://github.com/trussiumhq/trussium/commit/527962e99eb90d03a3b1e1589383711af4dc3ed0))


## v1.39.2 (2026-12-15)

### Bug Fixes

- **ci**: Use GITHUB_TOKEN instead of expired PAT in release workflow
  ([#546](https://github.com/trussiumhq/trussium/pull/546),
  [`dd5b039`](https://github.com/trussiumhq/trussium/commit/dd5b039f26b76ee958fc5de8050d5009a3ad23b6))


## v1.39.1 (2026-12-15)

### Bug Fixes

- Remove erroneous OLLAMA_BASE_URL chat fallback in non-chat capabilities
  ([#545](https://github.com/trussiumhq/trussium/pull/545),
  [`7063bf9`](https://github.com/trussiumhq/trussium/commit/7063bf912265374e47b8ec9009f056dcebf31387))

### Continuous Integration

- Allow publishing existing runtime tags to PyPI
  ([#537](https://github.com/trussiumhq/trussium/pull/537),
  [`3f23f1c`](https://github.com/trussiumhq/trussium/commit/3f23f1cca858faef047b222f77d357503326648a))

- Publish runtime package to PyPI with OIDC
  ([#535](https://github.com/trussiumhq/trussium/pull/535),
  [`022b352`](https://github.com/trussiumhq/trussium/commit/022b35299919230a1ea5cac94f3f483517cd3530))

### Documentation

- Clarify runtime maturity and positioning
  ([`4768e7e`](https://github.com/trussiumhq/trussium/commit/4768e7e64abb1a76090635ddc54aae6b48b90027))

- Classify cloud branch snapshots
  ([`2813267`](https://github.com/trussiumhq/trussium/commit/2813267e6f12577ae9afa8f43ff1cafd5b986594))

- Classify historical harness branches
  ([`06882ea`](https://github.com/trussiumhq/trussium/commit/06882eab67ed7f759992ad9ff1c3858697726e4c))

- Classify superseded provider branches
  ([`d7e5d43`](https://github.com/trussiumhq/trussium/commit/d7e5d439cfdf6630413f3c898d98ab80dc3a9324))

- Correct runtime PyPI tag example ([#538](https://github.com/trussiumhq/trussium/pull/538),
  [`82c23a0`](https://github.com/trussiumhq/trussium/commit/82c23a0b8dc2d75ff0b74693dda869de4dd52fe2))

- Record branch triage and sync policy
  ([`ddf5bac`](https://github.com/trussiumhq/trussium/commit/ddf5bac197b04121503900583289dcdf4403b54a))

- Record coordinated SDK runtime branch
  ([`236fc4f`](https://github.com/trussiumhq/trussium/commit/236fc4f9531bf89ce4d789b922ed1ed05d9531de))

- Record knowledge agent validation
  ([`30c8872`](https://github.com/trussiumhq/trussium/commit/30c8872516127544df032886d2bf6fd7b7976286))

- Record provider branch dispositions
  ([`486607f`](https://github.com/trussiumhq/trussium/commit/486607f8bc7f926d2721aef85a2faf69b8dd6e53))

- Record remaining branch triage and validation
  ([`72858c5`](https://github.com/trussiumhq/trussium/commit/72858c5230c60095edfead9ce15fd908f5af08fa))

- Remove branch triage record
  ([`cfe8323`](https://github.com/trussiumhq/trussium/commit/cfe8323d84d1258394e0ecd7c782a8f30db791e6))

- Use published runtime package in quick start
  ([#540](https://github.com/trussiumhq/trussium/pull/540),
  [`4fa24f4`](https://github.com/trussiumhq/trussium/commit/4fa24f466d306eea45e48d6d5e4a0e72e0745317))

### Testing

- Isolate provider defaults from local env
  ([`4ab0538`](https://github.com/trussiumhq/trussium/commit/4ab0538e150839971ca42bcd6fbf6a73d37e6367))


## v1.39.0 (2026-12-07)

### Features

- Bundle Gemini provider in runtime image
  ([`74755b2`](https://github.com/trussiumhq/trussium/commit/74755b23f7943e01d01425389f1e14722fecc404))


## v1.38.1 (2026-12-05)

### Bug Fixes

- **deps**: Refresh filelock to 4.3.3 ([#530](https://github.com/trussiumhq/trussium/pull/530),
  [`95e72df`](https://github.com/trussiumhq/trussium/commit/95e72df375e7e2965a7c5e39a35fc98046228b7a))


## v1.38.0 (2026-12-04)

### Bug Fixes

- **telemetry**: Handle read-only filesystem gracefully in SQLite init
  ([#526](https://github.com/trussiumhq/trussium/pull/526),
  [`b65e47e`](https://github.com/trussiumhq/trussium/commit/b65e47ef654ddbf1b1387267767ec8dd360c3e31))

### Features

- **telemetry**: Add TRUSSIUM_MODEL_PRICING_JSON and SQLite persistence
  ([#526](https://github.com/trussiumhq/trussium/pull/526),
  [`b65e47e`](https://github.com/trussiumhq/trussium/commit/b65e47ef654ddbf1b1387267767ec8dd360c3e31))

- **telemetry**: Externalize model pricing and persist daily history to SQLite
  ([#526](https://github.com/trussiumhq/trussium/pull/526),
  [`b65e47e`](https://github.com/trussiumhq/trussium/commit/b65e47ef654ddbf1b1387267767ec8dd360c3e31))

### Testing

- **models**: Expect context_length in ProviderModelResponse discovery test
  ([#524](https://github.com/trussiumhq/trussium/pull/524),
  [`44d17b1`](https://github.com/trussiumhq/trussium/commit/44d17b1eabea2fcead578b8261861eb55c6f52c2))

- **telemetry**: Add mypy type annotations to fixture parameters
  ([#526](https://github.com/trussiumhq/trussium/pull/526),
  [`b65e47e`](https://github.com/trussiumhq/trussium/commit/b65e47ef654ddbf1b1387267767ec8dd360c3e31))


## v1.37.0 (2026-12-04)

### Features

- **models**: Expose context_length on ProviderModelResponse
  ([#523](https://github.com/trussiumhq/trussium/pull/523),
  [`1b300f9`](https://github.com/trussiumhq/trussium/commit/1b300f91c9d13dd8ca3eaf49c65f913b79d21b6f))


## v1.36.1 (2026-12-04)

### Bug Fixes

- **telemetry**: Record provider token/cost metrics in /v1/chat/completions
  ([#522](https://github.com/trussiumhq/trussium/pull/522),
  [`a223f8c`](https://github.com/trussiumhq/trussium/commit/a223f8ca48ad245e48b003dfb038f325561c2766))


## v1.36.0 (2026-12-04)

### Features

- **telemetry**: Add model pricing table, cloud/local split, and daily history
  ([#521](https://github.com/trussiumhq/trussium/pull/521),
  [`fc7bafb`](https://github.com/trussiumhq/trussium/commit/fc7bafb868541716db8bfc26c859bb82a1c6aaaa))


## v1.35.0 (2026-12-04)

### Features

- **telemetry**: Expose per-provider latency, fallbacks, and token/cost metrics
  ([#519](https://github.com/trussiumhq/trussium/pull/519),
  [`bddb8b7`](https://github.com/trussiumhq/trussium/commit/bddb8b75da89ceaa4b10cfbb0383af6f492ee577))


## v1.34.0 (2026-12-03)

### Features

- **provider**: Support auto multi-provider routing in trussium serve
  ([#517](https://github.com/trussiumhq/trussium/pull/517),
  [`69e769e`](https://github.com/trussiumhq/trussium/commit/69e769e11bb36aec35b456b8df6eeafcac7effa8))

### Testing

- Satisfy mypy strict types in test_auto_routing_bootstrap
  ([#517](https://github.com/trussiumhq/trussium/pull/517),
  [`69e769e`](https://github.com/trussiumhq/trussium/commit/69e769e11bb36aec35b456b8df6eeafcac7effa8))


## v1.33.0 (2026-12-03)

### Code Style

- **ci**: Format chat files with ruff ([#509](https://github.com/trussiumhq/trussium/pull/509),
  [`b0458c0`](https://github.com/trussiumhq/trussium/commit/b0458c0c732b03337a96c6a42bc3421c31bc856b))

### Documentation

- **governance**: Add CODE_OF_CONDUCT.md, SECURITY.md, and ADOPTERS.md
  ([#513](https://github.com/trussiumhq/trussium/pull/513),
  [`b3da481`](https://github.com/trussiumhq/trussium/commit/b3da481e6c62c117c40dad951cb35f586d809be0))

- **sdk**: Document executeWorkflow() in TYPESCRIPT_SDK.md
  ([#511](https://github.com/trussiumhq/trussium/pull/511),
  [`3421317`](https://github.com/trussiumhq/trussium/commit/3421317d8801d2d129e17d86dd39157512a60c30))

### Features

- **provider**: Wire Gemini provider configuration into trussium serve
  ([#515](https://github.com/trussiumhq/trussium/pull/515),
  [`c64b8dc`](https://github.com/trussiumhq/trussium/commit/c64b8dcfd2745c0d4826b79a3add300ec2b17dc9))


## v1.32.1 (2026-12-02)

### Bug Fixes

- **ci**: Fall back to GITHUB_TOKEN in release workflow
  ([#507](https://github.com/trussiumhq/trussium/pull/507),
  [`fe80886`](https://github.com/trussiumhq/trussium/commit/fe808864935936981bfe9b311086227c05600992))


## v1.32.0 (2026-12-02)

### Features

- **chat**: Add structured tool-call and tool-result contracts
  ([#505](https://github.com/trussiumhq/trussium/pull/505),
  [`63c4ffd`](https://github.com/trussiumhq/trussium/commit/63c4ffd46876a9c7e229a682d46eb23144b0920b))


## v1.31.0 (2026-12-02)

### Features

- **chat**: Add normalized multimodal content blocks for vision
  ([#503](https://github.com/trussiumhq/trussium/pull/503),
  [`18f6977`](https://github.com/trussiumhq/trussium/commit/18f6977928260b2d1cf44a048cbd60700b2ebf3b))


## v1.30.2 (2026-11-17)

### Bug Fixes

- **security**: Enforce patched OpenTelemetry API minimum
  ([#501](https://github.com/trussiumhq/trussium/pull/501),
  [`16bae24`](https://github.com/trussiumhq/trussium/commit/16bae24389f49f287629bcaa628096e054919c35))

- **security**: Require patched OpenTelemetry API
  ([#501](https://github.com/trussiumhq/trussium/pull/501),
  [`16bae24`](https://github.com/trussiumhq/trussium/commit/16bae24389f49f287629bcaa628096e054919c35))

### Build System

- **deps**: Align OpenTelemetry API lock constraint
  ([#501](https://github.com/trussiumhq/trussium/pull/501),
  [`16bae24`](https://github.com/trussiumhq/trussium/commit/16bae24389f49f287629bcaa628096e054919c35))

### Testing

- Require patched OpenTelemetry dependency floor
  ([#501](https://github.com/trussiumhq/trussium/pull/501),
  [`16bae24`](https://github.com/trussiumhq/trussium/commit/16bae24389f49f287629bcaa628096e054919c35))


## v1.30.1 (2026-11-17)

### Bug Fixes

- **workflows**: Cancel execution on client disconnect
  ([#499](https://github.com/trussiumhq/trussium/pull/499),
  [`d5e588e`](https://github.com/trussiumhq/trussium/commit/d5e588ee6df1779dc560f9fcddbfde9096acf070))

### Build System

- **deps**: Refresh runtime lockfile for mypy update
  ([#472](https://github.com/trussiumhq/trussium/pull/472),
  [`2b77bda`](https://github.com/trussiumhq/trussium/commit/2b77bda707507490ecd7d3414c79ae1b5b850fc2))

### Chores

- **deps**: Bump opentelemetry-api from 1.45.1 to 1.45.2
  ([#497](https://github.com/trussiumhq/trussium/pull/497),
  [`f954c12`](https://github.com/trussiumhq/trussium/commit/f954c128153fa9404454c66552e4bd11c52818ba))

- **deps**: Bump virtualenv from 21.14.5 to 21.14.13
  ([#473](https://github.com/trussiumhq/trussium/pull/473),
  [`58da126`](https://github.com/trussiumhq/trussium/commit/58da126b92efe2e85a0826d18c3c9f3ee0be29e1))

- **deps**: Remediate vulnerable dependencies
  ([#473](https://github.com/trussiumhq/trussium/pull/473),
  [`58da126`](https://github.com/trussiumhq/trussium/commit/58da126b92efe2e85a0826d18c3c9f3ee0be29e1))

- **deps**: Remediate vulnerable development dependencies
  ([#471](https://github.com/trussiumhq/trussium/pull/471),
  [`50e5a97`](https://github.com/trussiumhq/trussium/commit/50e5a973679ab01f0995ea12fb1edc469ed75601))

- **deps-dev**: Synchronize mypy lockfile ([#489](https://github.com/trussiumhq/trussium/pull/489),
  [`a08364f`](https://github.com/trussiumhq/trussium/commit/a08364fa7487f373894180008872a7be2abd23cc))

- **deps-dev**: Update mypy requirement ([#472](https://github.com/trussiumhq/trussium/pull/472),
  [`2b77bda`](https://github.com/trussiumhq/trussium/commit/2b77bda707507490ecd7d3414c79ae1b5b850fc2))

- **deps-dev**: Update mypy requirement from <2.3.2,>=1.17.0 to >=1.17.0,<2.4.1
  ([#472](https://github.com/trussiumhq/trussium/pull/472),
  [`2b77bda`](https://github.com/trussiumhq/trussium/commit/2b77bda707507490ecd7d3414c79ae1b5b850fc2))

### Documentation

- Clarify minimatch advisory scope ([#493](https://github.com/trussiumhq/trussium/pull/493),
  [`d6e9890`](https://github.com/trussiumhq/trussium/commit/d6e9890a0509effe05325a6bdfdcb99b3c33ab71))

- Fix malformed Markdown security PR reference
  ([#482](https://github.com/trussiumhq/trussium/pull/482),
  [`ff6b9bc`](https://github.com/trussiumhq/trussium/commit/ff6b9bc56011e6951501ee441a653aee6628f62b))

- Reconcile release compatibility baseline ([#486](https://github.com/trussiumhq/trussium/pull/486),
  [`af2f147`](https://github.com/trussiumhq/trussium/commit/af2f147138ab24cc87afcf0bc35b064a13890501))

- Record minimatch source-level security evidence
  ([#496](https://github.com/trussiumhq/trussium/pull/496),
  [`372ad1e`](https://github.com/trussiumhq/trussium/commit/372ad1e135ff601046dba81d00cf67eff36c8f39))

- Refresh repository security coverage audit
  ([#494](https://github.com/trussiumhq/trussium/pull/494),
  [`60adf2c`](https://github.com/trussiumhq/trussium/commit/60adf2cf5a8d9d80db46bbd5c02d268a6f52dd8e))

- Refresh TypeScript security checkpoint ([#491](https://github.com/trussiumhq/trussium/pull/491),
  [`80cffef`](https://github.com/trussiumhq/trussium/commit/80cffef90bd96eb2ad5b5507102929146534899a))

- **security**: Document all TypeScript SDK alerts
  ([#484](https://github.com/trussiumhq/trussium/pull/484),
  [`c822a37`](https://github.com/trussiumhq/trussium/commit/c822a379defeb9f8bb270d51ba8afb2ac58b006a))

- **security**: Fix provider PR link rendering
  ([#477](https://github.com/trussiumhq/trussium/pull/477),
  [`4b52752`](https://github.com/trussiumhq/trussium/commit/4b527528cf1d2c723d19026172a65154c215495f))

- **security**: Fix repeated article ([#480](https://github.com/trussiumhq/trussium/pull/480),
  [`76c66d1`](https://github.com/trussiumhq/trussium/commit/76c66d1b09b75e5d8db74d922a970b946a653cf3))

- **security**: Record cross-repository audit remediation
  ([#476](https://github.com/trussiumhq/trussium/pull/476),
  [`69c1729`](https://github.com/trussiumhq/trussium/commit/69c1729416d69bac888d71c9355ac1e3df86935f))

- **security**: Record verified CodeQL and alert status
  ([#475](https://github.com/trussiumhq/trussium/pull/475),
  [`96fa77b`](https://github.com/trussiumhq/trussium/commit/96fa77b7aa9977967bbab1a5a5832843f23e7b26))

- **security**: Refresh upstream undici status
  ([#480](https://github.com/trussiumhq/trussium/pull/480),
  [`76c66d1`](https://github.com/trussiumhq/trussium/commit/76c66d1b09b75e5d8db74d922a970b946a653cf3))

- **security**: Refresh upstream undici status
  ([#478](https://github.com/trussiumhq/trussium/pull/478),
  [`8654cf1`](https://github.com/trussiumhq/trussium/commit/8654cf1f3e71b84009e4640f334b764c9a280f56))

- **security**: Update npm advisory checkpoint
  ([#480](https://github.com/trussiumhq/trussium/pull/480),
  [`76c66d1`](https://github.com/trussiumhq/trussium/commit/76c66d1b09b75e5d8db74d922a970b946a653cf3))

- **security**: Verify public repository coverage
  ([#474](https://github.com/trussiumhq/trussium/pull/474),
  [`a01b5a1`](https://github.com/trussiumhq/trussium/commit/a01b5a13c68edf9e429b32bb6cc96370dc22ccd1))

### Testing

- Verify cross-process agent workflow boundaries
  ([#469](https://github.com/trussiumhq/trussium/pull/469),
  [`530c143`](https://github.com/trussiumhq/trussium/commit/530c14335cb5f89175c2a7102e73c4d3f825ed3f))


## v1.30.0 (2026-10-06)

### Bug Fixes

- **deps**: Update urllib3 security fixes ([#468](https://github.com/trussiumhq/trussium/pull/468),
  [`ee5e877`](https://github.com/trussiumhq/trussium/commit/ee5e877fd15290322cd0e0b91b8c76720e1cc1cd))

### Documentation

- Record bounded MCP tool execution ([#464](https://github.com/trussiumhq/trussium/pull/464),
  [`edfb8e5`](https://github.com/trussiumhq/trussium/commit/edfb8e5b288c5eec3bfd89db9a7e659ea05d6c03))

### Features

- **tools**: Add fixed remote MCP adapter ([#468](https://github.com/trussiumhq/trussium/pull/468),
  [`ee5e877`](https://github.com/trussiumhq/trussium/commit/ee5e877fd15290322cd0e0b91b8c76720e1cc1cd))


## v1.29.1 (2026-09-24)

### Bug Fixes

- Sanitize provider diagnostics JSON ([#463](https://github.com/trussiumhq/trussium/pull/463),
  [`4dce1a3`](https://github.com/trussiumhq/trussium/commit/4dce1a349db66a98e8076b95e55a97c1eb0a3258))


## v1.29.0 (2026-09-24)

### Features

- Secure provider CLI diagnostics ([#462](https://github.com/trussiumhq/trussium/pull/462),
  [`0347ded`](https://github.com/trussiumhq/trussium/commit/0347deddf43b427d177bdacc06758934e2021680))


## v1.28.0 (2026-09-23)

### Chores

- **deps-dev**: Update mypy constraint and lockfile
  ([#456](https://github.com/trussiumhq/trussium/pull/456),
  [`006da60`](https://github.com/trussiumhq/trussium/commit/006da60d3ee07e7299da0468df1c68ef8d3d6997))

### Documentation

- Correct runtime repository link ([#459](https://github.com/trussiumhq/trussium/pull/459),
  [`8640304`](https://github.com/trussiumhq/trussium/commit/86403047f76ad4fc28426626a450df5bead07f36))

- Document standalone trussiumctl boundary
  ([`846dd9d`](https://github.com/trussiumhq/trussium/commit/846dd9d79780ddd76587bc3096a0d447fc2650f6))

- Refresh runtime v1.26 baseline ([#451](https://github.com/trussiumhq/trussium/pull/451),
  [`02c36c9`](https://github.com/trussiumhq/trussium/commit/02c36c9364c79e0f33519b7c307397fc70c97a22))

### Features

- Support OpenAI SDK v3 ([#461](https://github.com/trussiumhq/trussium/pull/461),
  [`3962a6d`](https://github.com/trussiumhq/trussium/commit/3962a6d01d2b3750acc6711c2ce69341bb94ae47))

### Testing

- Cover capability diagnostics details
  ([`ae0728a`](https://github.com/trussiumhq/trussium/commit/ae0728a84a7d928e699837205665c36a6a1380d3))


## v1.27.0 (2026-09-04)

### Features

- Show provider diagnostics details ([#449](https://github.com/trussiumhq/trussium/pull/449),
  [`d2def94`](https://github.com/trussiumhq/trussium/commit/d2def944a587b024bcc74b74bf02c9e75b4ed6b0))


## v1.26.0 (2026-09-04)

### Features

- Add text diagnostics output ([#447](https://github.com/trussiumhq/trussium/pull/447),
  [`c02adff`](https://github.com/trussiumhq/trussium/commit/c02adff8ca59f6d8af3f2171002b3c5d919c6f58))


## v1.25.0 (2026-09-03)

### Documentation

- Refresh runtime release baseline ([#443](https://github.com/trussiumhq/trussium/pull/443),
  [`fd8934a`](https://github.com/trussiumhq/trussium/commit/fd8934af715f45ea7713af7bf90d5c4b38c4d0f4))

### Features

- Filter provider diagnostics ([#445](https://github.com/trussiumhq/trussium/pull/445),
  [`75a4efa`](https://github.com/trussiumhq/trussium/commit/75a4efac9ab41d25bbf033c8d4e372b4cde72424))


## v1.24.0 (2026-09-03)

### Features

- Add runtime diagnostics command ([#441](https://github.com/trussiumhq/trussium/pull/441),
  [`0f18e5b`](https://github.com/trussiumhq/trussium/commit/0f18e5b254d0dd9e9c45d3d98cbf0e2093a7060b))


## v1.23.0 (2026-09-03)

### Documentation

- Add provider health verification examples
  ([#419](https://github.com/trussiumhq/trussium/pull/419),
  [`1577db6`](https://github.com/trussiumhq/trussium/commit/1577db6f18d29169c2b331309d28743dec14a275))

- Add provider task examples
  ([`f875a34`](https://github.com/trussiumhq/trussium/commit/f875a34b6286713aae0a451bfbd20290335ff713))

- Correct runtime repository URL ([#433](https://github.com/trussiumhq/trussium/pull/433),
  [`332d363`](https://github.com/trussiumhq/trussium/commit/332d363092ba6be2ba5039610caa04e13902edb0))

- Expand capability examples and troubleshooting
  ([#423](https://github.com/trussiumhq/trussium/pull/423),
  [`c0514e0`](https://github.com/trussiumhq/trussium/commit/c0514e0230fb3b5402964976ec88730d980d7fcc))

- Fix generated license link ([#429](https://github.com/trussiumhq/trussium/pull/429),
  [`47504fd`](https://github.com/trussiumhq/trussium/commit/47504fd84b691fc012a5a8eb71644ceb29a6baa6))

- Fix generated runtime license link ([#430](https://github.com/trussiumhq/trussium/pull/430),
  [`09edbfc`](https://github.com/trussiumhq/trussium/commit/09edbfcc4a309261408ad8b8b8cf1fedf7f5d634))

- Record long-term CLI boundary ([#437](https://github.com/trussiumhq/trussium/pull/437),
  [`7b4e691`](https://github.com/trussiumhq/trussium/commit/7b4e691ce78ba7e893060a503d1ed1d567761225))

- Refresh Kubernetes guide versions
  ([`9737842`](https://github.com/trussiumhq/trussium/commit/9737842a485acda3ab89c0c86b061c743936c504))

- Refresh operational security guidance ([#425](https://github.com/trussiumhq/trussium/pull/425),
  [`1551f76`](https://github.com/trussiumhq/trussium/commit/1551f767d40b7fd8101053eff19925bb5dddf8e8))

- Refresh release roadmap baseline ([#427](https://github.com/trussiumhq/trussium/pull/427),
  [`35023b5`](https://github.com/trussiumhq/trussium/commit/35023b5b763dcfbb24a20d5db784c5262e43bcba))

- Refresh SDK prerequisites and quick start
  ([#421](https://github.com/trussiumhq/trussium/pull/421),
  [`3eb76dd`](https://github.com/trussiumhq/trussium/commit/3eb76dd7726f8762787fee111416bbe626fd55e6))

### Features

- Refine runtime cli command contract ([#439](https://github.com/trussiumhq/trussium/pull/439),
  [`b176745`](https://github.com/trussiumhq/trussium/commit/b176745ae7e5b62004b9a08077ba9256f7bce371))


## v1.22.0 (2026-09-02)

### Features

- Add MCP tool result status
  ([`e45fb7a`](https://github.com/trussiumhq/trussium/commit/e45fb7a5cef3e47a828e126598df639d7a131ef5))


## v1.21.0 (2026-09-02)

### Documentation

- Document MCP status codes
  ([`fddbff7`](https://github.com/trussiumhq/trussium/commit/fddbff70e4fad5053be1b80e605031e9c67afa99))

### Features

- Handle MCP initialized notification
  ([`fddbff7`](https://github.com/trussiumhq/trussium/commit/fddbff70e4fad5053be1b80e605031e9c67afa99))


## v1.20.0 (2026-09-02)

### Features

- Paginate MCP tool discovery
  ([`2f9062d`](https://github.com/trussiumhq/trussium/commit/2f9062d3ea1661633633f9d0894c5a4aaf9284a7))


## v1.19.0 (2026-09-02)

### Features

- Expose MCP tool input schemas
  ([`3e933a8`](https://github.com/trussiumhq/trussium/commit/3e933a886d2d454d5aaac380350ed71144636158))


## v1.18.0 (2026-09-02)

### Documentation

- Close v1.17 release milestone
  ([`248f396`](https://github.com/trussiumhq/trussium/commit/248f396423adb3b7b75f89f3536921b176133945))

- Reconcile runtime v1.17 release
  ([`7309991`](https://github.com/trussiumhq/trussium/commit/730999196bb3f5ad499c22f115d12bad99495d2a))

- Reconcile runtime v1.17.1 baseline
  ([`de88826`](https://github.com/trussiumhq/trussium/commit/de88826be4bdbfbb799498862653b0d410112193))

### Features

- Add bounded MCP ping handshake
  ([`1b8f63e`](https://github.com/trussiumhq/trussium/commit/1b8f63e34d1644efcdbe24106f058302814e67d1))


## v1.17.1 (2026-09-01)

### Bug Fixes

- Normalize MCP tool errors
  ([`c5c31ae`](https://github.com/trussiumhq/trussium/commit/c5c31ae47b20bcb0d3161422cd1745987a7b26d5))


## v1.17.0 (2026-09-01)

### Documentation

- Add v2 release candidate manifest
  ([`aae72da`](https://github.com/trussiumhq/trussium/commit/aae72daf0f030cb7c72118f39827757cda0a4afb))

- Fix superseded release link
  ([`7bb7207`](https://github.com/trussiumhq/trussium/commit/7bb720727ebb17c1ee12d317177df0fce33817af))

- Mark superseded release candidate ([#392](https://github.com/trussiumhq/trussium/pull/392),
  [`7c40f6d`](https://github.com/trussiumhq/trussium/commit/7c40f6d84cdcd1da0f5d4d93105c3375c9b94b14))

- Prioritize bounded MCP execution
  ([`1da6d73`](https://github.com/trussiumhq/trussium/commit/1da6d73f455562993b567fddde83b74e1d136280))

- Reconcile agent runtime release readiness
  ([#390](https://github.com/trussiumhq/trussium/pull/390),
  [`44f2e0a`](https://github.com/trussiumhq/trussium/commit/44f2e0ac26d13c2da219bb5094410f386fc1eec9))

- Record agent runtime security review ([#388](https://github.com/trussiumhq/trussium/pull/388),
  [`ef3acb4`](https://github.com/trussiumhq/trussium/commit/ef3acb4bf6d717719477bdaa844ed78aa35a2327))

- Use compatibility-preserving minor release candidate
  ([`c35d6bd`](https://github.com/trussiumhq/trussium/commit/c35d6bdd125feae7e847d7168c42d9c5e9eb5a69))

### Features

- Add bounded MCP tool execution
  ([`1da6d73`](https://github.com/trussiumhq/trussium/commit/1da6d73f455562993b567fddde83b74e1d136280))

- Add opt-in MCP tool execution
  ([`1da6d73`](https://github.com/trussiumhq/trussium/commit/1da6d73f455562993b567fddde83b74e1d136280))

### Testing

- Cover authorization event privacy ([#384](https://github.com/trussiumhq/trussium/pull/384),
  [`13af0c0`](https://github.com/trussiumhq/trussium/commit/13af0c03193ef7cc19253d86e74bb207e2623ebb))

- Validate tool authorization metrics ([#386](https://github.com/trussiumhq/trussium/pull/386),
  [`9dca66d`](https://github.com/trussiumhq/trussium/commit/9dca66d36cda53a4b5de23a4d190d022004e8608))


## v1.16.0 (2026-09-01)

### Features

- Instrument tool authorization ([#382](https://github.com/trussiumhq/trussium/pull/382),
  [`0abf9a4`](https://github.com/trussiumhq/trussium/commit/0abf9a4a66f0dbe4f955f43cd2ab9e933532694f))


## v1.15.0 (2026-09-01)

### Features

- Integrate agent runtime tool authorization
  ([#380](https://github.com/trussiumhq/trussium/pull/380),
  [`8db7f5e`](https://github.com/trussiumhq/trussium/commit/8db7f5e2b7f3d27d1a23485e0c31f733e8617c0e))


## v1.14.0 (2026-09-01)

### Documentation

- Reconcile agent runtime readiness ([#374](https://github.com/trussiumhq/trussium/pull/374),
  [`3ea8bbd`](https://github.com/trussiumhq/trussium/commit/3ea8bbd409b2aa0b5a37e257893feba7df6fd49d))

### Features

- Add agent runtime policy adapters ([#376](https://github.com/trussiumhq/trussium/pull/376),
  [`a675787`](https://github.com/trussiumhq/trussium/commit/a675787f3d37f723f4671a2f25fbcf2ed7617e25))


## v1.13.0 (2026-09-01)

### Features

- Add workflow lifecycle metrics ([#372](https://github.com/trussiumhq/trussium/pull/372),
  [`3fcdf41`](https://github.com/trussiumhq/trussium/commit/3fcdf4160d587af9c13484839683d751c1dffb36))


## v1.12.0 (2026-09-01)

### Features

- Integrate workflow drain with app shutdown
  ([#370](https://github.com/trussiumhq/trussium/pull/370),
  [`a381940`](https://github.com/trussiumhq/trussium/commit/a381940f722290f4fc16e6a010bea3d63978eb75))


## v1.11.0 (2026-09-01)

### Features

- Add workflow shutdown drain lifecycle ([#368](https://github.com/trussiumhq/trussium/pull/368),
  [`362f126`](https://github.com/trussiumhq/trussium/commit/362f1268ad5d74b65cd3c9b9202047182cb8a76c))


## v1.10.0 (2026-09-01)

### Features

- Bound workflow audit delivery ([#366](https://github.com/trussiumhq/trussium/pull/366),
  [`6520bab`](https://github.com/trussiumhq/trussium/commit/6520babf697707e386475872c135223c9e801156))


## v1.9.0 (2026-09-01)

### Features

- Add injectable workflow audit sink ([#364](https://github.com/trussiumhq/trussium/pull/364),
  [`6f4927a`](https://github.com/trussiumhq/trussium/commit/6f4927a664cedaf99904e194c40c5b8aafcdbc33))


## v1.8.0 (2026-09-01)

### Features

- Define workflow audit record contract ([#362](https://github.com/trussiumhq/trussium/pull/362),
  [`21be15a`](https://github.com/trussiumhq/trussium/commit/21be15a3df3a839cb9a7a4b56cc01bfd4683d440))


## v1.7.0 (2026-09-01)

### Features

- Add workflow lifecycle events ([#360](https://github.com/trussiumhq/trussium/pull/360),
  [`865e6b2`](https://github.com/trussiumhq/trussium/commit/865e6b2d348c44e5973aebad0bde7b95a6429b68))

### Testing

- Type workflow lifecycle log assertion ([#360](https://github.com/trussiumhq/trussium/pull/360),
  [`865e6b2`](https://github.com/trussiumhq/trussium/commit/865e6b2d348c44e5973aebad0bde7b95a6429b68))


## v1.6.0 (2026-09-01)

### Features

- Add workflow admission policy ([#358](https://github.com/trussiumhq/trussium/pull/358),
  [`737768e`](https://github.com/trussiumhq/trussium/commit/737768eb49911655a09afe14c1290c61932c22c6))


## v1.5.0 (2026-09-01)

### Documentation

- Document workflow cancellation cleanup ([#354](https://github.com/trussiumhq/trussium/pull/354),
  [`2e167eb`](https://github.com/trussiumhq/trussium/commit/2e167ebc34947781c96e774233e04b5a5f336498))

### Features

- Expose bounded workflow execution api ([#356](https://github.com/trussiumhq/trussium/pull/356),
  [`84675a9`](https://github.com/trussiumhq/trussium/commit/84675a9f87b5114d6f59341e80b16e0058765a76))

### Testing

- Cover caller cancellation cleanup ([#354](https://github.com/trussiumhq/trussium/pull/354),
  [`2e167eb`](https://github.com/trussiumhq/trussium/commit/2e167ebc34947781c96e774233e04b5a5f336498))

- Cover workflow cancellation cleanup ([#354](https://github.com/trussiumhq/trussium/pull/354),
  [`2e167eb`](https://github.com/trussiumhq/trussium/commit/2e167ebc34947781c96e774233e04b5a5f336498))

- Cover workflow timeout cleanup ([#352](https://github.com/trussiumhq/trussium/pull/352),
  [`ff8219a`](https://github.com/trussiumhq/trussium/commit/ff8219ad9790491732212f1ebeab9425c4e885b7))


## v1.4.0 (2026-09-01)

### Features

- Validate workflow admission limits ([#350](https://github.com/trussiumhq/trussium/pull/350),
  [`0012cf3`](https://github.com/trussiumhq/trussium/commit/0012cf3683ddf145485bea5ce2ead99053508907))


## v1.3.0 (2026-09-01)

### Features

- Add parallel workflow groups ([#348](https://github.com/trussiumhq/trussium/pull/348),
  [`cc496a9`](https://github.com/trussiumhq/trussium/commit/cc496a97df02a5a0a52e915e2debf61edce6ddcf))


## v1.2.0 (2026-09-01)

### Documentation

- Add agent runtime review checklist ([#340](https://github.com/trussiumhq/trussium/pull/340),
  [`2e3d68f`](https://github.com/trussiumhq/trussium/commit/2e3d68f97d89c1d408c9d87653fe6404b1c65880))

- Correct repository architecture map ([#334](https://github.com/trussiumhq/trussium/pull/334),
  [`4f3130c`](https://github.com/trussiumhq/trussium/commit/4f3130c6eb8aac6fc957e79a2fcb0dfdf1067ea0))

- Define agent approval contract ([#334](https://github.com/trussiumhq/trussium/pull/334),
  [`4f3130c`](https://github.com/trussiumhq/trussium/commit/4f3130c6eb8aac6fc957e79a2fcb0dfdf1067ea0))

- Define agent approval contract ([#332](https://github.com/trussiumhq/trussium/pull/332),
  [`5df7f36`](https://github.com/trussiumhq/trussium/commit/5df7f36092791afdfe3d3862b4038d744cf6562a))

- Define agent tool policy ([#330](https://github.com/trussiumhq/trussium/pull/330),
  [`25dc5e6`](https://github.com/trussiumhq/trussium/commit/25dc5e692b72b8932c8c5a81f539d705653ad87d))

- Define agent workflow lifecycle ([#336](https://github.com/trussiumhq/trussium/pull/336),
  [`9ec25bf`](https://github.com/trussiumhq/trussium/commit/9ec25bfd79c15b791a88bc73e62675b1a7aa9424))

- Define agent workflow results ([#338](https://github.com/trussiumhq/trussium/pull/338),
  [`b6e23d0`](https://github.com/trussiumhq/trussium/commit/b6e23d00c427625265c57ff1c7e37b64331b69c0))

- Define agent workflow scope ([#344](https://github.com/trussiumhq/trussium/pull/344),
  [`af76c6e`](https://github.com/trussiumhq/trussium/commit/af76c6e0a9e48c5647ca6b514856d4ba8498e242))

- Record agent runtime review outcome ([#342](https://github.com/trussiumhq/trussium/pull/342),
  [`878ee6a`](https://github.com/trussiumhq/trussium/commit/878ee6a9c1d21b0aacaf5813143dece729e3e532))

### Features

- Add bounded workflow coordinator ([#346](https://github.com/trussiumhq/trussium/pull/346),
  [`a11207b`](https://github.com/trussiumhq/trussium/commit/a11207b02754cb9f090b14ff2bc8987bf69f728a))


## v1.1.0 (2026-08-31)

### Documentation

- Clarify post-capability roadmap ([#320](https://github.com/trussiumhq/trussium/pull/320),
  [`7d8238a`](https://github.com/trussiumhq/trussium/commit/7d8238a5b6eaa60666503b0d45eab7f67923d3c8))

- Clarify tool runtime foundation ([#326](https://github.com/trussiumhq/trussium/pull/326),
  [`b555601`](https://github.com/trussiumhq/trussium/commit/b5556011b2328a690b7c6178dcaba507b35c48e7))

- Define agent runtime tool contract ([#324](https://github.com/trussiumhq/trussium/pull/324),
  [`4775fb2`](https://github.com/trussiumhq/trussium/commit/4775fb229c0e814143948491608c8ff781c302cd))

- Define post-1.0 maintenance priority
  ([`fd87b67`](https://github.com/trussiumhq/trussium/commit/fd87b676379f54594a8c2faec6e502881588a6f4))

- Propose agent runtime boundary ([#322](https://github.com/trussiumhq/trussium/pull/322),
  [`df59f4c`](https://github.com/trussiumhq/trussium/commit/df59f4c8b9f379748ee75bce43a71cb7a1e30830))

### Features

- Add tool metadata discovery ([#328](https://github.com/trussiumhq/trussium/pull/328),
  [`4ef0a48`](https://github.com/trussiumhq/trussium/commit/4ef0a48b142cc4c752c66c42336f3dabdfc9f8f6))


## v1.0.0 (2026-08-31)

### Chores

- Enable reviewed major releases
  ([`7f7191c`](https://github.com/trussiumhq/trussium/commit/7f7191cba4566da42a39539822ba11816ca26746))

- **release**: Prepare 1.0.0
  ([`2d34899`](https://github.com/trussiumhq/trussium/commit/2d3489965532f42bc28bb0ebe0f1e147441915fa))

### Documentation

- Define 1.0 release readiness baseline
  ([`286ee43`](https://github.com/trussiumhq/trussium/commit/286ee435dd4dcade44abfafff5ffcf3c7373ed6d))

- Define 1.0 stability contract
  ([`d15ece8`](https://github.com/trussiumhq/trussium/commit/d15ece840f0c368324ac92464b2da5b481a64122))

- Prepare 1.0 release candidate manifest
  ([`a6b489c`](https://github.com/trussiumhq/trussium/commit/a6b489c152a8266a24644636d83daae8a13594d1))

- Refresh release baseline versions
  ([`9e16183`](https://github.com/trussiumhq/trussium/commit/9e16183d856180cf5bf1b3b2c2afd4f07fdb190a))

### Features

- Declare stable 1.0.0 runtime contract
  ([`fc705b7`](https://github.com/trussiumhq/trussium/commit/fc705b7a6dbaf171c1072f465d58756780c601f6))


## v0.98.1 (2026-08-30)

### Bug Fixes

- Remediate dependency vulnerabilities
  ([`dc08a2c`](https://github.com/trussiumhq/trussium/commit/dc08a2c5ba47583a22b2c6e1905314a9ab11117f))

### Continuous Integration

- Complete security and release verification
  ([`a9adfef`](https://github.com/trussiumhq/trussium/commit/a9adfefdcb9068e0cb15640e2906203a34283c69))

### Documentation

- Close identity governance milestone
  ([`86096ec`](https://github.com/trussiumhq/trussium/commit/86096ec708b3f3dcf2514ec238e6bc1601ef05a2))

- Reconcile completed milestones
  ([`748ac4e`](https://github.com/trussiumhq/trussium/commit/748ac4e70cbf11e4870532f71eb67bdaab57761d))

- Synchronize governance references
  ([`9f7acd1`](https://github.com/trussiumhq/trussium/commit/9f7acd185139d85864d8cdda2c5410dfbe876fac))


## v0.98.0 (2026-08-29)

### Features

- Add provider policy isolation
  ([`6e23d8e`](https://github.com/trussiumhq/trussium/commit/6e23d8ec793314229204b30491b4af990a8ee50f))


## v0.97.0 (2026-08-29)

### Features

- Add bounded audit events
  ([`3c55753`](https://github.com/trussiumhq/trussium/commit/3c55753f0edbee4184e8dbbd57e8d72dff875b66))


## v0.96.0 (2026-08-29)

### Features

- Add provider-neutral usage export interface
  ([`a7e161e`](https://github.com/trussiumhq/trussium/commit/a7e161e5a7e4c87afb823f60bafb2cb8279b3798))


## v0.95.0 (2026-08-29)

### Features

- Enforce identity usage quotas
  ([`7be1e5b`](https://github.com/trussiumhq/trussium/commit/7be1e5b67dbb222265e0d2fd48a5b03557aa3050))


## v0.94.0 (2026-08-29)

### Features

- Add usage metering and token accounting
  ([`6c127d2`](https://github.com/trussiumhq/trussium/commit/6c127d2503ca5461728228dd8143aabf736ab0e9))


## v0.93.0 (2026-08-29)

### Features

- Add identity-aware rate limiting
  ([`7493455`](https://github.com/trussiumhq/trussium/commit/7493455b0ec74d9042c9dbd2fa5c6b1feebd7d3e))


## v0.92.0 (2026-08-29)

### Features

- Enforce capability authorization
  ([`b94ef58`](https://github.com/trussiumhq/trussium/commit/b94ef587d5d1496d86bc895d178469bddcd7752b))


## v0.91.0 (2026-08-29)

### Features

- Bind API keys to runtime identities
  ([`a152761`](https://github.com/trussiumhq/trussium/commit/a1527610f54cb7f7a592baacdc0eefb01597c6bd))


## v0.90.0 (2026-08-29)

### Features

- Propagate application identity context
  ([`8e9f410`](https://github.com/trussiumhq/trussium/commit/8e9f41092d3846fde24891f7d29711167a0b8ea9))


## v0.89.0 (2026-08-29)

### Features

- Propagate project identity context
  ([`467cce6`](https://github.com/trussiumhq/trussium/commit/467cce665438cae294426338a582fa3e1c22e384))


## v0.88.0 (2026-08-28)

### Features

- Propagate tenant identity context
  ([`467d55e`](https://github.com/trussiumhq/trussium/commit/467d55ee94ab870e8cece9381ff2eb7aeeb5ae30))


## v0.87.0 (2026-08-28)

### Documentation

- Complete routing resilience milestone ([#267](https://github.com/trussiumhq/trussium/pull/267),
  [`660e012`](https://github.com/trussiumhq/trussium/commit/660e0123589e59a9d48605616a6ae6da2d6a3544))

### Features

- Add runtime API key authentication
  ([`d78a8c4`](https://github.com/trussiumhq/trussium/commit/d78a8c498078e78ef1b00c24663260a710e4455b))


## v0.86.0 (2026-08-28)

### Features

- Add routing retry budgets ([#265](https://github.com/trussiumhq/trussium/pull/265),
  [`3c15f19`](https://github.com/trussiumhq/trussium/commit/3c15f19117e2b7a7f5a9cb0fb211ed9d1d4eccd8))


## v0.85.0 (2026-08-28)

### Features

- Add chat idempotency ([#263](https://github.com/trussiumhq/trussium/pull/263),
  [`cff82d2`](https://github.com/trussiumhq/trussium/commit/cff82d27ef542e4141fcc2874f64acdd2b2bbb52))


## v0.84.0 (2026-08-28)

### Features

- Add routing metrics and trace linkage ([#261](https://github.com/trussiumhq/trussium/pull/261),
  [`d4d41ad`](https://github.com/trussiumhq/trussium/commit/d4d41ad620e2e532cc3a81cbe457d4729189b603))


## v0.83.0 (2026-08-28)

### Features

- Add routing decision telemetry ([#259](https://github.com/trussiumhq/trussium/pull/259),
  [`f329e91`](https://github.com/trussiumhq/trussium/commit/f329e91444869c240c44384b6d924f5eb92c4517))


## v0.82.0 (2026-08-28)

### Features

- Add health aware provider routing ([#257](https://github.com/trussiumhq/trussium/pull/257),
  [`6b664df`](https://github.com/trussiumhq/trussium/commit/6b664df76d6b7c09815455e86380f19e7a30e27b))


## v0.81.0 (2026-08-28)

### Features

- Add provider circuit breaker ([#255](https://github.com/trussiumhq/trussium/pull/255),
  [`f80bbdb`](https://github.com/trussiumhq/trussium/commit/f80bbdb248af3487969b37e480be8acd4ebd01fa))


## v0.80.0 (2026-08-28)

### Features

- Add chat model fallback ([#253](https://github.com/trussiumhq/trussium/pull/253),
  [`4f57620`](https://github.com/trussiumhq/trussium/commit/4f57620d20c0f0a1e722cb98f3367c02acc7f8bd))


## v0.79.0 (2026-08-28)

### Features

- Integrate chat provider fallback ([#251](https://github.com/trussiumhq/trussium/pull/251),
  [`86492b8`](https://github.com/trussiumhq/trussium/commit/86492b87d889e0310fa3dc5bbfca836854d10de8))


## v0.78.0 (2026-08-28)

### Bug Fixes

- Type provider fallback test ([#249](https://github.com/trussiumhq/trussium/pull/249),
  [`ebed652`](https://github.com/trussiumhq/trussium/commit/ebed6520d2616d0fa2bae56a8d426a57460cbe07))

### Features

- Add deterministic provider fallback ([#249](https://github.com/trussiumhq/trussium/pull/249),
  [`ebed652`](https://github.com/trussiumhq/trussium/commit/ebed6520d2616d0fa2bae56a8d426a57460cbe07))


## v0.77.0 (2026-08-28)

### Bug Fixes

- Avoid retry policy import cycle ([#247](https://github.com/trussiumhq/trussium/pull/247),
  [`eb573a8`](https://github.com/trussiumhq/trussium/commit/eb573a8137c86958b5619acc2c700e1e3f0cba89))

### Features

- Integrate provider retries into execution
  ([#247](https://github.com/trussiumhq/trussium/pull/247),
  [`eb573a8`](https://github.com/trussiumhq/trussium/commit/eb573a8137c86958b5619acc2c700e1e3f0cba89))


## v0.76.0 (2026-08-27)

### Features

- Add bounded provider retry policy ([#245](https://github.com/trussiumhq/trussium/pull/245),
  [`6d4c034`](https://github.com/trussiumhq/trussium/commit/6d4c0341f83122ba71e9699f4836d5f8aa2c0b1e))


## v0.75.0 (2026-08-27)

### Documentation

- Define API versioning policy ([#237](https://github.com/trussiumhq/trussium/pull/237),
  [`93caf6c`](https://github.com/trussiumhq/trussium/commit/93caf6c6667e2dabc834d0d02b9ae68d68a3bbfa))

- Link runnable client example ([#239](https://github.com/trussiumhq/trussium/pull/239),
  [`ed18e48`](https://github.com/trussiumhq/trussium/commit/ed18e4881d9dedfe204bf86edd29ae6b23b6517b))

- Publish production API reference ([#241](https://github.com/trussiumhq/trussium/pull/241),
  [`c44c65f`](https://github.com/trussiumhq/trussium/commit/c44c65f592e5634413f34ea2f0321812e2eeaea9))

### Features

- Add provider priority routing ([#243](https://github.com/trussiumhq/trussium/pull/243),
  [`602e414`](https://github.com/trussiumhq/trussium/commit/602e41469d88bb98c18cab6321a029312f790ce0))


## v0.74.0 (2026-08-27)

### Features

- Refine capability request validation ([#235](https://github.com/trussiumhq/trussium/pull/235),
  [`68e018f`](https://github.com/trussiumhq/trussium/commit/68e018f7bb9b745a09c6af5bdf428f3c8212f85a))


## v0.73.0 (2026-08-27)

### Features

- Add bounded model aliasing ([#233](https://github.com/trussiumhq/trussium/pull/233),
  [`b0a5f84`](https://github.com/trussiumhq/trussium/commit/b0a5f84595db684daeb50cae344915ff34354f49))


## v0.72.0 (2026-08-27)

### Documentation

- Mark managed provider milestone complete ([#229](https://github.com/trussiumhq/trussium/pull/229),
  [`5274cc9`](https://github.com/trussiumhq/trussium/commit/5274cc9929d6163e1636163f6bb1189f03546379))

- Reconcile provider capability reporting ([#225](https://github.com/trussiumhq/trussium/pull/225),
  [`54c691e`](https://github.com/trussiumhq/trussium/commit/54c691e2ce30ef741f64e46c90bb46818f91e272))

- Reconcile provider credential validation ([#227](https://github.com/trussiumhq/trussium/pull/227),
  [`bb26518`](https://github.com/trussiumhq/trussium/commit/bb26518cae4b64e3444c608e1ae7a2c7e16b906a))

### Features

- Standardize HTTP error envelopes ([#231](https://github.com/trussiumhq/trussium/pull/231),
  [`4869ae5`](https://github.com/trussiumhq/trussium/commit/4869ae59c380b1ed098bec0586406a46b69ebf4b))


## v0.71.0 (2026-08-27)

### Documentation

- Reconcile completed roadmap milestones
  ([`55938d1`](https://github.com/trussiumhq/trussium/commit/55938d12fe9cb0dafde5b0956c09858e2eaadf4f))

### Features

- Add provider health reporting
  ([`a9c2fe1`](https://github.com/trussiumhq/trussium/commit/a9c2fe18024bb38bf0a7b3973b7583f4dc5a3ea5))


## v0.70.0 (2026-08-27)

### Features

- Dispatch runtime releases for compatibility review
  ([#219](https://github.com/trussiumhq/trussium/pull/219),
  [`fe18842`](https://github.com/trussiumhq/trussium/commit/fe18842ad0737f0814864b4aabe1397fbac9c5ea))


## v0.69.0 (2026-08-27)

### Features

- Add provider model discovery ([#217](https://github.com/trussiumhq/trussium/pull/217),
  [`27c46e4`](https://github.com/trussiumhq/trussium/commit/27c46e46e1c87c3b81d3b3572071af0ce589cd32))


## v0.68.0 (2026-08-27)

### Features

- Add explicit provider plugin loader ([#215](https://github.com/trussiumhq/trussium/pull/215),
  [`711bbd0`](https://github.com/trussiumhq/trussium/commit/711bbd0670ee84417c9ac5b74ced2734c70b7ae2))


## v0.67.0 (2026-08-26)

### Features

- Add provider lifecycle management ([#213](https://github.com/trussiumhq/trussium/pull/213),
  [`bb63626`](https://github.com/trussiumhq/trussium/commit/bb63626c26133d80a87c44969bfe43e771359acc))


## v0.66.0 (2026-08-26)

### Features

- Add provider discovery endpoint ([#211](https://github.com/trussiumhq/trussium/pull/211),
  [`0eb7fad`](https://github.com/trussiumhq/trussium/commit/0eb7fadfadb61361b5c2cc2d398867c910cbc967))


## v0.65.0 (2026-08-26)

### Features

- Add sealed provider registry ([#209](https://github.com/trussiumhq/trussium/pull/209),
  [`7162f95`](https://github.com/trussiumhq/trussium/commit/7162f95607b69fe2f2f2b20db30117e80a4c7d99))


## v0.64.0 (2026-08-26)

### Documentation

- Document Piper speech adapter ([#205](https://github.com/trussiumhq/trussium/pull/205),
  [`c4a80a3`](https://github.com/trussiumhq/trussium/commit/c4a80a3d75bfd54ae2204d14c857ae7e0e9cfb3b))

### Features

- Define provider metadata contract ([#207](https://github.com/trussiumhq/trussium/pull/207),
  [`95a7ec6`](https://github.com/trussiumhq/trussium/commit/95a7ec62b3c0d7dcca92c00c2640602b2014b342))


## v0.63.0 (2026-08-26)

### Code Style

- Format speech availability test ([#203](https://github.com/trussiumhq/trussium/pull/203),
  [`13efb80`](https://github.com/trussiumhq/trussium/commit/13efb80b882774bbfd68309cc11cff0431599e58))

### Features

- **openai**: Add speech provider adapter ([#203](https://github.com/trussiumhq/trussium/pull/203),
  [`13efb80`](https://github.com/trussiumhq/trussium/commit/13efb80b882774bbfd68309cc11cff0431599e58))

### Testing

- Include speech in availability expectations
  ([#203](https://github.com/trussiumhq/trussium/pull/203),
  [`13efb80`](https://github.com/trussiumhq/trussium/commit/13efb80b882774bbfd68309cc11cff0431599e58))


## v0.62.0 (2026-08-26)

### Documentation

- Document SDK translation parity ([#199](https://github.com/trussiumhq/trussium/pull/199),
  [`b25fe4c`](https://github.com/trussiumhq/trussium/commit/b25fe4c07973dc2cef6f307cc808894a20290af7))

### Features

- **capabilities**: Add text to speech contract
  ([#201](https://github.com/trussiumhq/trussium/pull/201),
  [`54bb97d`](https://github.com/trussiumhq/trussium/commit/54bb97dd3bc9fdc86b848ed735b589f7b1285c62))

- **capabilities**: Add text-to-speech contract
  ([#201](https://github.com/trussiumhq/trussium/pull/201),
  [`54bb97d`](https://github.com/trussiumhq/trussium/commit/54bb97dd3bc9fdc86b848ed735b589f7b1285c62))

### Testing

- Satisfy strict speech mypy ([#201](https://github.com/trussiumhq/trussium/pull/201),
  [`54bb97d`](https://github.com/trussiumhq/trussium/commit/54bb97dd3bc9fdc86b848ed735b589f7b1285c62))


## v0.61.0 (2026-08-26)

### Documentation

- Link LibreTranslate provider ([#195](https://github.com/trussiumhq/trussium/pull/195),
  [`70dc227`](https://github.com/trussiumhq/trussium/commit/70dc227808cd281b40d6b5295ab97f7386ce0cd3))

### Features

- Add translation example flow ([#197](https://github.com/trussiumhq/trussium/pull/197),
  [`431e4ca`](https://github.com/trussiumhq/trussium/commit/431e4ca4eee93f25a352f2618db72e2fcefcaa7b))


## v0.60.0 (2026-08-26)

### Continuous Integration

- Retrigger pull request checks ([#191](https://github.com/trussiumhq/trussium/pull/191),
  [`b4b8755`](https://github.com/trussiumhq/trussium/commit/b4b875506c4421623a63e244a8f8c3ef6748a520))

### Documentation

- Add provider plugin template ([#187](https://github.com/trussiumhq/trussium/pull/187),
  [`2e55513`](https://github.com/trussiumhq/trussium/commit/2e555139a6419753a0db5433ac5abd333928ea9a))

- Complete self-hosted operations guide ([#183](https://github.com/trussiumhq/trussium/pull/183),
  [`f232ca4`](https://github.com/trussiumhq/trussium/commit/f232ca437c89cb6740ca81b7dc6ea73e72356ddd))

- Define provider plugin loading boundary ([#185](https://github.com/trussiumhq/trussium/pull/185),
  [`4ca88b5`](https://github.com/trussiumhq/trussium/commit/4ca88b55f1772acfc588c66ecc10abe46276bbc8))

- Link community Anthropic provider ([#191](https://github.com/trussiumhq/trussium/pull/191),
  [`b4b8755`](https://github.com/trussiumhq/trussium/commit/b4b875506c4421623a63e244a8f8c3ef6748a520))

- Link community vLLM provider ([#189](https://github.com/trussiumhq/trussium/pull/189),
  [`11ee8c1`](https://github.com/trussiumhq/trussium/commit/11ee8c12db92dc6169a3cc72c7514d5c0cfd6065))

### Features

- **capabilities**: Add translation contract
  ([#193](https://github.com/trussiumhq/trussium/pull/193),
  [`b161062`](https://github.com/trussiumhq/trussium/commit/b161062d1929779cf427425fbd2481d2d80e7663))

### Testing

- Satisfy strict translation mypy ([#193](https://github.com/trussiumhq/trussium/pull/193),
  [`b161062`](https://github.com/trussiumhq/trussium/commit/b161062d1929779cf427425fbd2481d2d80e7663))


## v0.59.0 (2026-08-26)

### Documentation

- Add application integration guide ([#175](https://github.com/trussiumhq/trussium/pull/175),
  [`9421aa6`](https://github.com/trussiumhq/trussium/commit/9421aa68dda52351d2b5d8962d218b40a51c0976))

- Add capability development guide ([#173](https://github.com/trussiumhq/trussium/pull/173),
  [`6225f9a`](https://github.com/trussiumhq/trussium/commit/6225f9a3781c9e983fe8cb21e7707344b725c4a3))

- Add local development guide ([#177](https://github.com/trussiumhq/trussium/pull/177),
  [`474c99b`](https://github.com/trussiumhq/trussium/commit/474c99b8327dd36949f4c164554a4b8cea892fe8))

- Add plugin development kit guide ([#179](https://github.com/trussiumhq/trussium/pull/179),
  [`334230e`](https://github.com/trussiumhq/trussium/commit/334230e25f63200bb839b791f038a917c64f74cb))

- Add provider development guide ([#171](https://github.com/trussiumhq/trussium/pull/171),
  [`66238af`](https://github.com/trussiumhq/trussium/commit/66238afd48af1a4e2f5a717076ef6dc8eeca2f9f))

### Features

- Add complete Python example application ([#181](https://github.com/trussiumhq/trussium/pull/181),
  [`36d257c`](https://github.com/trussiumhq/trussium/commit/36d257c24e0f07c301e9c38fc4b621cd051999a3))


## v0.58.0 (2026-08-26)

### Features

- Add self-hosted project template ([#169](https://github.com/trussiumhq/trussium/pull/169),
  [`95caecb`](https://github.com/trussiumhq/trussium/commit/95caecb35dfa33f70ffd5e84eeb61a8a2b9ff84f))


## v0.57.0 (2026-08-26)

### Documentation

- Defer TypeScript npm publication ([#159](https://github.com/trussiumhq/trussium/pull/159),
  [`bb43c90`](https://github.com/trussiumhq/trussium/commit/bb43c9012f2ff3462ba9b0be22867c0de732ec01))

- Link dedicated TypeScript SDK ([#157](https://github.com/trussiumhq/trussium/pull/157),
  [`78fcd8a`](https://github.com/trussiumhq/trussium/commit/78fcd8a367ff3129a34df6f04e3a3d6f00b0a2e0))

- Link Python and Go SDK examples ([#165](https://github.com/trussiumhq/trussium/pull/165),
  [`78969e2`](https://github.com/trussiumhq/trussium/commit/78969e2e73def9c828250c880d7bfd1a089918d8))

- Link TypeScript runnable example ([#163](https://github.com/trussiumhq/trussium/pull/163),
  [`a37da4b`](https://github.com/trussiumhq/trussium/commit/a37da4ba0b413fc0c46c45de253ddc469242111e))

- Record TypeScript SDK parity ([#161](https://github.com/trussiumhq/trussium/pull/161),
  [`77224a8`](https://github.com/trussiumhq/trussium/commit/77224a823f1a63c4dc7983962deb960e796cdd87))

- **operations**: Add self-hosted guide ([#152](https://github.com/trussiumhq/trussium/pull/152),
  [`fb071b8`](https://github.com/trussiumhq/trussium/commit/fb071b8c897ca9f858799518cb9484c72519f5f6))

### Features

- **cli**: Add capability inspection command
  ([#167](https://github.com/trussiumhq/trussium/pull/167),
  [`061c74e`](https://github.com/trussiumhq/trussium/commit/061c74edbe1d9e44b06b40dfafdcfb30fc65b2b7))

### Refactoring

- Extract language SDKs from runtime ([#155](https://github.com/trussiumhq/trussium/pull/155),
  [`822c43c`](https://github.com/trussiumhq/trussium/commit/822c43c0fe8934d7dded0636de8cc1403941235c))

### Testing

- Tolerate wrapped SDK documentation ([#161](https://github.com/trussiumhq/trussium/pull/161),
  [`77224a8`](https://github.com/trussiumhq/trussium/commit/77224a823f1a63c4dc7983962deb960e796cdd87))


## v0.56.0 (2026-08-25)

### Features

- **sdk**: Add videos and tools ([#150](https://github.com/trussiumhq/trussium/pull/150),
  [`676c448`](https://github.com/trussiumhq/trussium/commit/676c4487ef4bfce581aa105ba8dc1c34952a0cc0))


## v0.55.0 (2026-08-25)

### Code Style

- **sdk**: Format reranking and batch methods
  ([#148](https://github.com/trussiumhq/trussium/pull/148),
  [`6c1e880`](https://github.com/trussiumhq/trussium/commit/6c1e880aee7d7a5c3826d6de6bbca1fb85b25aaf))

### Features

- **sdk**: Add reranking and batches ([#148](https://github.com/trussiumhq/trussium/pull/148),
  [`6c1e880`](https://github.com/trussiumhq/trussium/commit/6c1e880aee7d7a5c3826d6de6bbca1fb85b25aaf))


## v0.54.0 (2026-08-25)

### Features

- **sdk**: Add images and transcription ([#146](https://github.com/trussiumhq/trussium/pull/146),
  [`ad625a0`](https://github.com/trussiumhq/trussium/commit/ad625a0d4f331d2e68ef153f9b3b111013e8c585))


## v0.53.0 (2026-08-24)

### Documentation

- **api**: Add runnable usage examples ([#142](https://github.com/trussiumhq/trussium/pull/142),
  [`931d63c`](https://github.com/trussiumhq/trussium/commit/931d63cda37310eb758e8169ec0d07eb12841292))

### Features

- **sdk**: Add embeddings and moderation ([#144](https://github.com/trussiumhq/trussium/pull/144),
  [`3ee3722`](https://github.com/trussiumhq/trussium/commit/3ee3722bf91bae62bd36db067fec753fdc009647))


## v0.52.0 (2026-08-21)

### Features

- **sdk**: Add initial Python client ([#140](https://github.com/trussiumhq/trussium/pull/140),
  [`662b51c`](https://github.com/trussiumhq/trussium/commit/662b51cf4bb709a4aa5eaa37c73638137cd583bf))


## v0.51.0 (2026-08-21)

### Documentation

- Add project logo
  ([`3dacccb`](https://github.com/trussiumhq/trussium/commit/3dacccb0e62f7738b511e10e86bff2326c2fc608))

- Add project maintainers
  ([`dbac154`](https://github.com/trussiumhq/trussium/commit/dbac154a821eb0355721d3644239df9402393158))

### Features

- **cli**: Add runtime command foundation ([#136](https://github.com/trussiumhq/trussium/pull/136),
  [`5742931`](https://github.com/trussiumhq/trussium/commit/5742931678676c644d7a7c4f15ce159057c57e0b))


## v0.50.0 (2026-08-21)

### Features

- **batches**: Add batch inference jobs ([#134](https://github.com/trussiumhq/trussium/pull/134),
  [`f92a941`](https://github.com/trussiumhq/trussium/commit/f92a9418b06a3a4b7a060723a24438523e9ad9ae))


## v0.49.0 (2026-08-20)

### Features

- **tools**: Add controlled tool execution ([#132](https://github.com/trussiumhq/trussium/pull/132),
  [`777d4ec`](https://github.com/trussiumhq/trussium/commit/777d4ecf162fd74c5f9d6a16c3897972d603e9fc))


## v0.48.0 (2026-08-20)

### Chores

- **deps**: Bump docker/build-push-action from 6 to 7
  ([#117](https://github.com/trussiumhq/trussium/pull/117),
  [`6098d57`](https://github.com/trussiumhq/trussium/commit/6098d57abca44b2bb31bedc5039d64b015ab4b5f))

- **deps**: Bump docker/metadata-action from 5 to 6
  ([#118](https://github.com/trussiumhq/trussium/pull/118),
  [`177b3e3`](https://github.com/trussiumhq/trussium/commit/177b3e3db2bbcc6924bc8e483734724f6e516b2e))

- **deps**: Bump docker/setup-buildx-action from 3 to 4
  ([#119](https://github.com/trussiumhq/trussium/pull/119),
  [`6c0072f`](https://github.com/trussiumhq/trussium/commit/6c0072fc6e7acb7a650d04fd6d893459b8c18f95))

- **deps**: Bump docker/setup-qemu-action from 3 to 4
  ([#115](https://github.com/trussiumhq/trussium/pull/115),
  [`9c0705d`](https://github.com/trussiumhq/trussium/commit/9c0705d9d7821600317c50dc91c84d922afaa77d))

### Features

- **capabilities**: Add video generation jobs
  ([#130](https://github.com/trussiumhq/trussium/pull/130),
  [`c0cc909`](https://github.com/trussiumhq/trussium/commit/c0cc909de5e2c7893cf611b2415e8a2cae62e849))


## v0.47.0 (2026-08-20)

### Features

- **capabilities**: Add reranking ([#127](https://github.com/trussiumhq/trussium/pull/127),
  [`58e0b25`](https://github.com/trussiumhq/trussium/commit/58e0b255e951c38421d3d8f71b57ed72be5f396b))


## v0.46.0 (2026-08-20)

### Features

- **capabilities**: Add audio transcription
  ([#124](https://github.com/trussiumhq/trussium/pull/124),
  [`d661de6`](https://github.com/trussiumhq/trussium/commit/d661de64745a049ba58b075d14aaf2856c94778e))

### Testing

- **packaging**: Cover audio transcription dependency
  ([#124](https://github.com/trussiumhq/trussium/pull/124),
  [`d661de6`](https://github.com/trussiumhq/trussium/commit/d661de64745a049ba58b075d14aaf2856c94778e))


## v0.45.0 (2026-08-20)

### Features

- **capabilities**: Add image generation capability
  ([#122](https://github.com/trussiumhq/trussium/pull/122),
  [`75f074a`](https://github.com/trussiumhq/trussium/commit/75f074a3cb4413b5bf6203560398da3c8dea8447))


## v0.44.0 (2026-08-20)

### Features

- **capabilities**: Add moderation capability
  ([#120](https://github.com/trussiumhq/trussium/pull/120),
  [`0e85ad7`](https://github.com/trussiumhq/trussium/commit/0e85ad7484b517af0e3a6bdd62b7c8faf4d01fc0))


## v0.43.0 (2026-08-20)

### Features

- **capabilities**: Add embeddings capability
  ([#114](https://github.com/trussiumhq/trussium/pull/114),
  [`c649533`](https://github.com/trussiumhq/trussium/commit/c649533de7812967626caa97c9a67b495ee1d304))


## v0.42.0 (2026-08-20)

### Chores

- **deps**: Bump actions/checkout from 4 to 7
  ([#13](https://github.com/trussiumhq/trussium/pull/13),
  [`00e0ad3`](https://github.com/trussiumhq/trussium/commit/00e0ad3f74ef15d55534a185cf613c0b9a894d9b))

- **deps**: Bump actions/setup-python from 5 to 7
  ([#16](https://github.com/trussiumhq/trussium/pull/16),
  [`c5a629a`](https://github.com/trussiumhq/trussium/commit/c5a629aea4448a2dd4024bddb34b3ac5a6fd5c31))

- **deps**: Bump astral-sh/setup-uv from 5 to 7
  ([#15](https://github.com/trussiumhq/trussium/pull/15),
  [`da7b2aa`](https://github.com/trussiumhq/trussium/commit/da7b2aa6deb71d4920d28dd7fa3ad1e55adfe2b4))

- **deps**: Bump docker/login-action from 3 to 4
  ([#63](https://github.com/trussiumhq/trussium/pull/63),
  [`0391d11`](https://github.com/trussiumhq/trussium/commit/0391d11064d1cbb6f4b44c8e617aefda60ac9fbf))

- **deps**: Bump github/codeql-action from 3 to 4
  ([#41](https://github.com/trussiumhq/trussium/pull/41),
  [`80ff11e`](https://github.com/trussiumhq/trussium/commit/80ff11ea31d8c906bac020d0d59ab589c0aa0fdc))

### Features

- **capabilities**: Add health reporting ([#112](https://github.com/trussiumhq/trussium/pull/112),
  [`b49f01f`](https://github.com/trussiumhq/trussium/commit/b49f01fa10e8e3dc7b3ea703422eca5d9e9b9ec5))


## v0.41.0 (2026-08-19)

### Features

- **capabilities**: Add availability reporting
  ([#110](https://github.com/trussiumhq/trussium/pull/110),
  [`9ab80d3`](https://github.com/trussiumhq/trussium/commit/9ab80d3c036a0c8efdeed5f39f45098fa4752b78))


## v0.40.0 (2026-08-18)

### Features

- **capabilities**: Add lifecycle management
  ([#108](https://github.com/trussiumhq/trussium/pull/108),
  [`c334862`](https://github.com/trussiumhq/trussium/commit/c3348625c100a8b706dfd55b0b28d9673599d7e9))


## v0.39.0 (2026-08-18)

### Features

- **capabilities**: Add capability middleware
  ([#106](https://github.com/trussiumhq/trussium/pull/106),
  [`d7cbc4f`](https://github.com/trussiumhq/trussium/commit/d7cbc4f48525f245e4606b602ef13c14b47e7e71))


## v0.38.0 (2026-08-18)

### Features

- **capabilities**: Add execution pipeline ([#104](https://github.com/trussiumhq/trussium/pull/104),
  [`2eb67f0`](https://github.com/trussiumhq/trussium/commit/2eb67f016767e7d62ecefa9f25402cba1f8525a1))


## v0.37.0 (2026-08-18)

### Features

- **capabilities**: Add metadata discovery ([#102](https://github.com/trussiumhq/trussium/pull/102),
  [`0edd411`](https://github.com/trussiumhq/trussium/commit/0edd411556244b3eeedff264272237a55f719520))


## v0.36.0 (2026-08-18)

### Features

- **capabilities**: Add core capability registry
  ([#100](https://github.com/trussiumhq/trussium/pull/100),
  [`9f2b71d`](https://github.com/trussiumhq/trussium/commit/9f2b71def3d603ffc68579201827e53c28e28db9))


## v0.35.0 (2026-08-18)

### Features

- **runtime**: Add component health reporting
  ([`271ac6d`](https://github.com/trussiumhq/trussium/commit/271ac6d916e1ef8daea74b1dc5978622bf4bf93b))


## v0.34.0 (2026-08-18)

### Features

- **runtime**: Add service registry
  ([`343071a`](https://github.com/trussiumhq/trussium/commit/343071a6a152ce25427413c40dcd159e5c2cf1fb))


## v0.33.0 (2026-08-18)

### Features

- **runtime**: Add service lifecycle hooks
  ([`d17e4d0`](https://github.com/trussiumhq/trussium/commit/d17e4d0fb31b8939351419869c0866f562e3c125))


## v0.32.0 (2026-08-12)

### Features

- **runtime**: Add unified exception hierarchy
  ([`2e34f94`](https://github.com/trussiumhq/trussium/commit/2e34f941bd19f65bcbee12a750cd6c4287277fad))


## v0.31.0 (2026-08-12)

### Features

- **runtime**: Add dependency-aware readiness
  ([`da6ce92`](https://github.com/trussiumhq/trussium/commit/da6ce92b35f1d67235ce4e0315c345a3c38b0df5))


## v0.30.0 (2026-08-12)

### Features

- **observability**: Add runtime alerting guidance
  ([`e083eef`](https://github.com/trussiumhq/trussium/commit/e083eef271a5b449c3fe8b3640751f024f7d38cc))


## v0.29.0 (2026-08-12)

### Features

- **observability**: Add portable runtime dashboards
  ([`210ed05`](https://github.com/trussiumhq/trussium/commit/210ed059695821852554db6f0a554561e8d7e917))


## v0.28.0 (2026-08-12)

### Features

- **observability**: Add structured operational logs
  ([`d0dd218`](https://github.com/trussiumhq/trussium/commit/d0dd21827d47637baaebfe39cf4c09608d04f861))


## v0.27.0 (2026-08-12)

### Documentation

- Align Helm v0.3.0 release references
  ([`06a5f68`](https://github.com/trussiumhq/trussium/commit/06a5f6843c09529b53c10169c45c4871c18ee691))

### Features

- **observability**: Add distributed tracing
  ([`28a4355`](https://github.com/trussiumhq/trussium/commit/28a43555fe2d2dde0b7a8fb34456adf514a79a77))


## v0.26.0 (2026-08-11)

### Documentation

- Document Helm v0.2 autoscaling release
  ([`7c045db`](https://github.com/trussiumhq/trussium/commit/7c045db8b99aa0b913292ffeb31fa0eb6beb3d4a))

### Features

- **observability**: Add OpenTelemetry instrumentation
  ([`6671eff`](https://github.com/trussiumhq/trussium/commit/6671effc589acccc61ffa6a93eeb04299532fe3b))


## v0.25.0 (2026-08-11)

### Documentation

- Document official Helm chart release
  ([`18ac523`](https://github.com/trussiumhq/trussium/commit/18ac523068c35658b841efaa6c959d2557b93a4b))

### Features

- **observability**: Add runtime metrics and autoscaling
  ([`da942f9`](https://github.com/trussiumhq/trussium/commit/da942f93079e48a306cbb98f0ca1d0d01c44dcba))


## v0.24.0 (2026-08-05)

### Features

- **kubernetes**: Add production manifests
  ([`ec60909`](https://github.com/trussiumhq/trussium/commit/ec60909cd761ce00a96e1c3369f927e3af9d4781))


## v0.23.0 (2026-08-05)

### Features

- **runtime**: Validate graceful shutdown
  ([`e16d0fe`](https://github.com/trussiumhq/trussium/commit/e16d0fec299a9e2553f48e04a8dc415fbd59c81b))


## v0.22.0 (2026-08-05)

### Features

- **packaging**: Validate distribution artifacts
  ([`1627a0d`](https://github.com/trussiumhq/trussium/commit/1627a0dbca4e78d3b0a63a40aa27dfd3d5e11a44))


## v0.21.1 (2026-08-05)

### Bug Fixes

- **container**: Dispatch publication after release
  ([`acd6d16`](https://github.com/trussiumhq/trussium/commit/acd6d162a477b4b5e0767ccf7c000b8adf431713))


## v0.21.0 (2026-08-05)

### Features

- **container**: Add production image packaging
  ([`ea05644`](https://github.com/trussiumhq/trussium/commit/ea0564479494fdf1380e1293ab882dddb0755c66))


## v0.20.0 (2026-08-05)

### Features

- **provider**: Validate Ollama compatibility
  ([`ea4832d`](https://github.com/trussiumhq/trussium/commit/ea4832ded5233f93053f65af2d1ebef747554467))


## v0.19.0 (2026-08-05)

### Features

- **testing**: Add end-to-end runtime suite
  ([`d21cb0e`](https://github.com/trussiumhq/trussium/commit/d21cb0e58944fb6b5b9013b39c7c70d12bbf0ab6))


## v0.18.0 (2026-08-05)

### Features

- **runtime**: Enforce provider timeouts
  ([`1569395`](https://github.com/trussiumhq/trussium/commit/1569395f99e15cff36153272624ee88f140df66d))


## v0.17.0 (2026-08-05)

### Features

- **runtime**: Handle client disconnects
  ([`1a6484a`](https://github.com/trussiumhq/trussium/commit/1a6484ab03090a7c642d3ce166cf0687f45312fd))


## v0.16.0 (2026-08-05)

### Features

- **observability**: Add provider execution logging
  ([`c30ea88`](https://github.com/trussiumhq/trussium/commit/c30ea886a24fea5631d8c5d6acd509644cbef4f3))


## v0.15.0 (2026-08-05)

### Features

- **observability**: Add capability execution logging
  ([`155757b`](https://github.com/trussiumhq/trussium/commit/155757b9adaf024098dcb21480e63b968c9f2280))


## v0.14.0 (2026-08-05)

### Features

- **runtime**: Add execution context propagation
  ([`720f95d`](https://github.com/trussiumhq/trussium/commit/720f95dccc279df152c1de864378334dc4bc8247))


## v0.13.0 (2026-08-04)

### Features

- **observability**: Add structured request logging
  ([`2cb9749`](https://github.com/trussiumhq/trussium/commit/2cb9749de4030ba7d69585f963724a4fc8d9f159))


## v0.12.0 (2026-08-04)

### Features

- **runtime**: Add request correlation IDs
  ([`b1fa7a8`](https://github.com/trussiumhq/trussium/commit/b1fa7a893f888e21ea51b26195c58dc6b8bbba68))


## v0.11.0 (2026-07-28)

### Features

- **api**: Normalize non-streaming provider errors
  ([`9726bb9`](https://github.com/trussiumhq/trussium/commit/9726bb9f50830595e9fe91712c9efb2cddb0fb5f))


## v0.10.0 (2026-07-24)

### Features

- **api**: Stream chat completions over SSE
  ([`6fcfb1a`](https://github.com/trussiumhq/trussium/commit/6fcfb1afcdcc48f1829381f21a35cb611d35cdf1))


## v0.9.0 (2026-07-23)

### Bug Fixes

- **test**: Fix formatting
  ([`ebc8e49`](https://github.com/trussiumhq/trussium/commit/ebc8e497f07aa8a5e7ca1fea6e0a3e2cda62ddc7))

### Features

- **api**: Expose chat completion endpoint
  ([`f0316d1`](https://github.com/trussiumhq/trussium/commit/f0316d15a3ca15ff717f739f056b21a7023d8c65))


## v0.8.0 (2026-07-23)

### Features

- **openai**: Implement chat capability adapter
  ([`51fe14e`](https://github.com/trussiumhq/trussium/commit/51fe14e4b944a6a70a01e6978552e95cd7dab854))


## v0.7.0 (2026-07-23)

### Features

- **chat**: Define capability provider interface
  ([`5f1b498`](https://github.com/trussiumhq/trussium/commit/5f1b49804e0f0df5f49abcfbdcff96b5649822fe))


## v0.6.0 (2026-07-23)

### Features

- **chat**: Add normalized completion contracts
  ([`079e232`](https://github.com/trussiumhq/trussium/commit/079e2324aa0c0206f2ed9ceb59c6ea15b307b1cc))


## v0.5.0 (2026-07-23)

### Bug Fixes

- **test**: Modify ddefault port from 8080 to 9000
  ([`8ab6b3f`](https://github.com/trussiumhq/trussium/commit/8ab6b3fcb34a798d1591a9bca272a22e06bf1a32))

### Features

- **api**: Add health check endpoints
  ([`d8624e3`](https://github.com/trussiumhq/trussium/commit/d8624e3e258de4f2181439ce9aa0fc354faa7341))


## v0.4.0 (2026-07-23)

### Features

- **app**: Implement application composition root
  ([`9aa843f`](https://github.com/trussiumhq/trussium/commit/9aa843fe74998bfe6dd8bd1d776f7de55e629925))


## v0.3.0 (2026-07-23)

### Features

- **config**: Implement application settings
  ([`21ffefc`](https://github.com/trussiumhq/trussium/commit/21ffefcce90b2504c41f4209a6eb65e2c812d976))


## v0.2.0 (2026-07-23)

### Documentation

- **adr**: Define runtime bootstrap architecture
  ([`1370f20`](https://github.com/trussiumhq/trussium/commit/1370f2028ed798bc0e865be1ef8bafc5c5ac790c))

### Features

- **runtime**: Bootstrap package structure
  ([`c960beb`](https://github.com/trussiumhq/trussium/commit/c960beb830c70129fa73a03172d2531686926b54))


## v0.1.3 (2026-07-23)

### Bug Fixes

- **ci**: Modify GH_TOKEN to test semantic versioning
  ([`1feafd7`](https://github.com/trussiumhq/trussium/commit/1feafd735a583b44866396cd6d2fed9002319b91))


## v0.1.2 (2026-07-23)

### Bug Fixes

- **ci**: Test semantic release automation
  ([`0823f66`](https://github.com/trussiumhq/trussium/commit/0823f66b5fa51987e2a2b64ca3b6076b9933899b))

- **ci**: Test semantic release automation
  ([`64efa29`](https://github.com/trussiumhq/trussium/commit/64efa2960eda71c8d8196f7d66539be40e980605))


## v0.1.1 (2026-07-23)

### Bug Fixes

- **ci**: Test semantic release automation
  ([`2824172`](https://github.com/trussiumhq/trussium/commit/282417229a27b67b86fc349b006232688bce9b5d))

- **ci**: Verify semantic release pipeline
  ([`9d06250`](https://github.com/trussiumhq/trussium/commit/9d062508a93cb30a100385e4f96550ee90bce9d0))

- **release**: Allow zero-version releases
  ([`197a61a`](https://github.com/trussiumhq/trussium/commit/197a61a9ff4d1b3896c53e791714b068e88daecf))


## v0.1.0 (2026-07-23)

- Initial Release
