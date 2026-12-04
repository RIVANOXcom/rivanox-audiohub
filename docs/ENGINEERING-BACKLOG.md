# AudioHub engineering backlog, defects and optimization register

**Last reviewed:** 2026-11-06 (AUDIO-01 operator reference only; older branch history retained). Project `PJ2611-0001:R001`.
This is the persistent, GitHub-readable task register for continued PAPA
development. Status must always refer to **which branch and evidence**
were verified; a green draft PR or GitHub Actions artifact is never a
hardware acceptance or a product release. Workbench tracks AH-001..009
requirements and validation leases. Keep this file, PR descriptions and
issue links synchronized when a task changes.

Legend: `IMPLEMENTED-DRAFT` = code exists only on an unmerged branch;
`SOURCE-CI` = tests passed in a named run; `HARDWARE-OPEN` = physical
test absent; `BLOCKED` = a specific trust/decision dependency exists.
No entry is `DONE` until its acceptance criteria are evidenced.

## P0: cannot ship without these gates

| ID | Current evidence / defect | Next executable action | Acceptance |
| --- | --- | --- | --- |
| SECURITY-01 | Public repo `main` has no effective ruleset (API `[]` on 2026-11-05). | Owner applies [GitHub ruleset guide](GITHUB-SECURITY-RULESET.md), verifies active main target, PR + Source checks and zero bypass. | Direct pushes/force-push/delete to main blocked; PR CI continues. |
| BOOT-01 / AH-001 | Firstboot status binds to loopback in draft PR #15 and integrated image chain, but ownership claim and phone setup are absent. | Decide physical/out-of-band owner proof, implement authenticating API and recovery without shared default passwords, test attack paths. | Owner-only initial claim, replay/rate/CSRF/session/recovery security and real phone proof. |
| OWNER-01 / AH-005 | Offline physical-claim policies, durable records and Ed25519 sketches in draft PRs #5/#16/#17/#18; no verified owner onboarding. | Threat-model pairing race, device proof and secure first-claim transport; integrate isolated owner identity with UI. | Real owner claim and nonowner rejection on Pi, durable/reboot/recovery success. |
| AUDIO-01 / AH-009 | Native ARM64 operator-only S2 image and bundled offline HTML viewer exist on isolated Draft PR304, but **no actual Pi4 + Edifier audible playback report**. The older PR75 image is only a historical snapshot and MUST NOT be treated as the current image. | Follow the [version-independent exact-build Pi4 first-boot guide](FIRST-PI-ALPHA-TEST.md): require successful source and native ARM64 CI for the **same intended source SHA**, the matching non-expired five-file ZIP, independent ZIP/image/viewer SHA256 checks, original-SD/audio backups and an approved safe shutdown procedure; obtain a **separate human decision** before any spare-SD flash. Do not infer sound from CI or a JSON USB flag. | Human-confirmed audible playback with hardware notes, controlled reboot/unplug checks and a separately authorized secure operator session; no release from CI alone. |
| SEC-LAN-01 / AH-002 | Scream UDP 48 kHz source is bundled but OFF; its IP filter is spoofable, no encryption or sender authentication. | Choose authenticated Windows transport or isolate/manual-only engineering mode; prohibit auto listener. | Only enrolled sender accepted; negative network replay/spoof and loss tests. |
| AUDIO-02 / AH-003 | 3-source gain budget integrated draft #24/#25; **not a measured limiter**. | Lab full-scale summed peak measurements; implement actual safety limiter or keep conservative restricted controls. | No unsafe clipping in real three-way stress tests with Edifier and USB output. |
| COMPLIANCE-01 / AH-008 | Source package inventory draft #14, actual exported rootfs SBOM and licensing incomplete. | Extract binary/package SPDX SBOM from built rootfs, audit firmware/Codecs and MS-PL Scream driver distribution (currently NOT bundled). | Reviewed third-party notices, obligations and EU/DE hardware/software applicability. |
| RELEASE-01 / AH-006 | Native ARM64 Actions image is **UNVERIFIED ALPHA**; 0 official GitHub Releases. | Build from reviewed integrated SHA, signed/reproducible provenance, hash, archive/legal/security scan and owner release gate. | Verified hardware, security, compliance, signed digest and owner-approved official release. |

## P1: next product functionality / UX

| ID | Current state | Next action and acceptance |
| --- | --- | --- |
| INPUT-01 / AH-004 | New draft input naming model under development: stable technical slots `music/laptop/tablet` display as Input 1–3; labels can be browser-local and safely set by local audiohub CLI, **no owner API**. | Implement owner-authenticated save/sync, link browser/device state, editable default names, migrations and restarts; no label leakage in public status. |
| INPUT-02 / AH-002 | **IMPLEMENTED-DRAFT PR #29:** offline source-routing policy assigns two explicit Bluetooth peers and the manually enabled LAN source to any three distinct internal EQ slots; local file lock, strict perms, conflict rejection and fail-closed runtime enforcement. **Not an owner-authenticated UI nor proof that Bluetooth peers are trusted.** | Complete owner-verified enrollment/CSRF + phone UI, real Pi4 two-A2DP and manual LAN bench acceptance. See [routing lab guide](FLEXIBLE-SOURCE-ROUTING-LAB.md), [Issue #27](https://github.com/RIVANOXcom/rivanox-audiohub/issues/27). |
| UX-01 / AH-004 | Five-language `en/de/es/fr/it` UI is a browser preview; volume/EQ buttons are **not live audio controls**. | Authenticated owner API with CSRF, validated mixer changes, state-sync and optimistic concurrency; accessible phone-first tests in every locale. |
| WIFI-01 / AH-001 | No secure headless phone Wi-Fi setup, no lost-network recovery. | Physical bootstrap and authenticated provisioning in isolated local channel; never store/share credentials in GitHub or boot-partition diagnostic. |
| BT-01 / AH-005/AH-009 | Pi4 dual-A2DP receiver capability never tested. The continuation branch adds a read-only four-phase local observation helper plus strict POSIX offline review of a private, bounded version-2 report. The report carries fixed image source/pi-gen/run metadata and the reviewer can compare an independently chosen source SHA, but neither the copied JSON nor its identity is authenticated and all hardware/release gates remain false. | Run the helper on the isolated Pi4/Edifier bench with two independent authorized senders; review the canonical report against the exact verified artifact source SHA, then have a human assess the physical evidence. If unsupported, verify a USB BT dongle or alternate network input. |
| WIN-01 / AH-002 | External Windows Scream driver must be installed/unicast manually; no automated safe setup. | Propose supported authenticated Windows client/protocol, installer/legal review, onboarding and reconnect tests. |
| EQ-01 / AH-003 | Three individual filter-chain EQ virtual sinks generated at install time; change propagation not user-controlled. | Safe atomic EQ update path and no-glitch reload under authenticated owner; test clipping and real graph routing. |
| STATUS-01 / AH-009 | SD offline 10-minute report source+image exist; physical execution not witnessed, file absent may be ambiguous. | Test FAT mount, one-shot sandbox, timestamps and recovery; add identifiable but privacy-safe failure states without MAC/SSID. |
| IO-01 / AH-007 | Recovery and backoff source tests; intermittent real USB and BlueZ behavior unmeasured. | Stress hotplug/power loss/wrong default sink, threshold alerts and small logs. |
| RADIO-01 | Internet radio/favorites is UI-only, not implemented. | After owner/wifi trust, add safe user-managed streams and media catalog, avoid uncontrolled metadata fetch. |

## P2: quality, maintenance and developer operations

| ID | Problem / optimization | Acceptance |
| --- | --- | --- |
| CI-01 | Source-checks workflow uses `actions/checkout@v4` / Node 20 runtime; prior GitHub deprecation warning. | Evaluate compatible current pinned SHA dependencies; update after trusted CI, no blind workflow rewrite. |
| CI-02 | Image artifacts expire (~30 days) and require GitHub login, missing from Releases by design. | README latest artifact, SHA, provenance and retention always linkable; never claim verified release. |
| CI-03 | Large number of **stacked, unmerged draft PRs** on older `main` complicates review. | Owner-approved dependency-ordered integration after hardware/security readiness; avoid destructive rebases or clobbering branches. |
| DOC-01 | README/old roadmap may still cite a 4 Nov artifact or unverified image as pending, and the naming used to imply mandatory phone/laptop/tablet. | Keep docs/PROJECT-HANDOFF.md, README, issues and this backlog synchronized at each verified CI/PR checkpoint. |
| TEST-01 | Mocked PipeWire tests do not validate on-device `pw-loopback` command compatibility, WirePlumber rule, `pw-cat` player or real EQ graph. | Capture redacted Pi4 graph and verify actual output/latency with accepted hardware. |
| TEST-02 | No long-run fault injection, 24h uptime, thermal/power, low-memory or SD endurance test. | 24h reliable playback and recovery with measured evidence. |
| SEC-02 | Rename API must never be added unauthenticated to loopback-only status service, and labels should not be treated as owner identity. | Tests prove public API read-only/redacted, file private 0600, no symlinks/control chars. |
| SEC-03 | Ensure GitHub App permission scopes remain least-privilege and public images do not contain secrets; no ruleset bypass. | Human repository admin verifies permission list and exported rootfs scan. |
| SEC-04 | GitHub sign-in for Actions artifact downloads does **not** make the public repository source private: visitors can read/fork/propose PRs but have no push/merge rights without authorization. | Owner verifies collaborators/Apps and main-only Ruleset in Issue #28; maintain guest read-only rights, no blanket AI admin bypass. |
| LOCALIZATION-01 | Five supported languages need parity, rename error/status messages and screen-reader review. | Automated keys parity + real keyboard/screen reader/mobile checks. |
| LEGAL-01 | AGPL/commercial dual licensing policy and voluntary support need separate distribution review. | Legal applicability and accurate third-party attribution documented before distribution. |

## Licensing, funding and release infrastructure (2026-11-05)

- **MONETIZE-01 / Legal review:** The existing `LICENSE` is AGPL-3.0-only, including commercial permission with **no mandatory royalties**. RIVANOX can separately negotiate commercial licenses for rights it controls. Final contract, actual chain of title, contributor grant and real rootfs third-party obligations remain unresolved; do **not** promise exclusivity or change `LICENSE` without legal review. See [COMMERCIAL-LICENSING.md](COMMERCIAL-LICENSING.md).
- **MONETIZE-02 / Voluntary support:** Existing GitHub `.github/FUNDING.yml` has `ko_fi: RIVANOX`, and README already links the account. New isolated release/distribution development branch adds prominent, responsive **five-language** optional support section to the web UI and README; it explicitly says donations do not buy licenses/support or unlock functions. GitHub owner may need to enable Sponsorships under Settings → General → Features. Payout status has not been checked.
- **RELEASE-02 / Offline preflight:** New `scripts/release_bundle_audit.py` verifies exact 3-file preview ZIP extraction, source SHA/pi-gen/run provenance, streamed image SHA256 and full XZ integrity, rejects forged approval, symlinks, extra files and unauthorized archive contents. New native ARM64 preview pipeline runs it before upload, **always NO-GO**. See [RELEASE-DISTRIBUTION.md](RELEASE-DISTRIBUTION.md) and test suite. Official `publish-image.yml` remains a failing safety hold; no published GitHub Releases.
- **RELEASE-03 / Public download:** Before a full public GitHub Release, operator needs evidence of Pi4 Edifier audible playback, headless owner/wifi security, three-way mixing, legal SBOM, release/permission safety, reproducible checksum and an explicit owner publication decision. Public Releases and login-only, expiring Actions artifacts are different distribution channels.
- **TEST-04 / Source CI:** Five translated funding statements, accurate AGPL rights, no paywall, existing publication hold and negative artifact integrity tests must all stay green. Future change to license or monetization must pass an independent legal policy review.

## Source evidence and dependency map

- Main unchanged at `84303e22b14da9e876ec6288af376671fd9898a9` when checked 2026-11-05; no GitHub Releases.
- Earlier audio/first-boot security drafts #5–#10 and #13–#18 are **not** automatically included in main.
- Windows prototype chain #11 → #12 → #19: manual-only Scream receiver and bounded PCM buffer.
- Native preview / security / diagnostic / audio integration chain:
  **#6 → #20 → #21 → #22 → #23 → #24 → #25** (all stacked **draft**).
- PR #25 source SHA `ed89d4ede47cf026d4dc49a41bc8088207dbe4d1`:
  GitHub [source CI 42057376647](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42057376647) **159 Python tests SUCCESS**;
  [ARM64 image CI 42057278883](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42057278883) **SUCCESS**, **48/48 rootfs checks**, ZIP [#13428684879](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42057278883/artifacts/13428684879), exp. 2026-12-05.
- Independently reviewed gain safety PR #9 is ported into draft #24; BT ownership challenge drafts #16–#18 are **not equivalent** to working phone setup.
- **PR #26** separate stacked naming/handoff branch SHA `9e612290841ed586effc19ca37d2edab479d4524`, CI [42064478374](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42064478374) SUCCESS 172 tests; native ARM64 [42064465468](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42064465468) SUCCESS 50/50 rootfs, [artifact #13433476966](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42064465468/artifacts/13433476966) (expires 2026-12-05).
- **PR #29** new stacked flexible source bindings (offline local routing policy and synthetic 3-channel tests), based exactly on PR #26. Source CI must be reverified on its final head before claiming success; a new ARM64 image is needed to contain the change. No explicit route assignment via phone, no owner authentication, no Pi4 hardware evidence.
- **Active stack:** #6 → #20 → #21 → #22 → #23 → #24 → #25 → #26 → **#29**, all **unmerged drafts**, main untouched.
- Follow-up issues opened specifically for the current user requirements: [#27 owner-verified input names and routing](https://github.com/RIVANOXcom/rivanox-audiohub/issues/27) and [#28 owner-only main branch ruleset setup](https://github.com/RIVANOXcom/rivanox-audiohub/issues/28).
- Primary issues: [#1 security onboarding](https://github.com/RIVANOXcom/rivanox-audiohub/issues/1), [#2 physical Pi/Edifier](https://github.com/RIVANOXcom/rivanox-audiohub/issues/2), [#3 audio/network](https://github.com/RIVANOXcom/rivanox-audiohub/issues/3), [#4 authenticated web UI](https://github.com/RIVANOXcom/rivanox-audiohub/issues/4).

## Resume protocol after a lost chat

1. Read [PROJECT-HANDOFF.md](PROJECT-HANDOFF.md) and this ledger; verify live PR heads, CI conclusions, artifact expiry and `main` (do not trust stale SHA).
2. Open PAPA Workbench session `PJ2611-0001:R001` and claim the next truly open AH requirement without overwriting a concurrent lease.
3. Select the **exact, last verified stacked head** and create a **new branch**; never blindly update an active peer PR or merge to `main`.
4. Fix source + tests + documentation, get actual GitHub CI run/commit SHA, only claim image if the complete native ARM64 artifact upload and checksum succeeded.
5. Attach evidence to PR, relevant issue and Workbench. Update next action, blocker and source hashes in this file and PROJECT-HANDOFF.
6. All physical Pi4/Edifier, security, release, settings/permissions and deployment gates remain human-authorized. Never claim hardware PASS or release from code tests alone.

 
## Diagnostic fidelity / TEST-03 (2026-11-05)

- Current isolated [PR #30](https://github.com/RIVANOXcom/rivanox-audiohub/pull/30) layers hardware acceptance visibility over already verified PR #29 flexible 3-source route policy: read-only independent PR #13 hardware topology preflight ported, plus real PipeWire Link node IDs inspections, 10+ malformed/duplicate/privacy graph tests and firstboot SD report numeric links/3 direct EQ-to-USB edges only. USB sink presence, default selection, PipeWire links, and actual audible sound are **four different levels of evidence**. The graph's direct-link count can be 0 when adapters exist; never call it hardware failure or GO without on-device proof.
- Next step: inspect a REAL, locally captured **redacted** Pi4 PipeWire graph when operator provides it, add adapter/port-level topology mapping, measure audible Edifier USB and dual A2DP feasibility. Keep raw MACs, serials, SSIDs and link metadata out of public issues.
- PR #30 source CI and full native ARM64 rootfs+XZ+SHA256 artifact upload need exact final SHA verification. Existing #29 image artifact #13441980660 remains source-only experimental and does NOT contain this new diagnostic.

## 2026-11-05 package-inventory continuation (stacked from PR #31)

The standalone rootfs package-inventory branch adds Python extraction from
actual pi-gen rootfs dpkg status, safe hashes of available Debian copyright
files, an independently validated/redacted `ROOTFS-PACKAGES.json` and a
manifest-v2 SHA binding before temporary test ZIP upload. It **cannot** prove
license rights or audio hardware: missing copyright count is visible and
`legal_review_approved=false` cannot be overridden. The public Release
workflow is still blocked; AGPL LICENSE and main remain unchanged. Update
status with exact CI evidence from the final new PR; no claim before tests.

## 2026-11-05 approved business direction: Model C, pending legal activation

Owner chooses source-available future RIVANOX-owned code; private
non-commercial permission free, commercial/organizational use by
separate written license. Current repository LICENSE is still AGPL,
including commercial rights to prior valid recipients. New isolated
license-review draft branch `wd-papa-20261105-model-c-licensing-transition`
based on PR #34 tested source SHA `c28a61bea275f8602458c2961e06454430cc4319`.
`LICENSE-C-DRAFT.md` and `docs/licensing/RIGHTS-AUDIT-2026-11-05.md`
contain proposed terms and evidence gaps; review status and CI are
fail closed. **P0 LEGAL-C-01:** identity/ownership/contributor provenance,
AI-authorship and imported code. **P0 LEGAL-C-02:** actual binary and
corresponding source/third-party legal clearance. **P0 LEGAL-C-03:**
qualified contract review, final explicit owner LICENSE/tag approval.
No blanket relicense, no auto-release, no permissions change.

## 2026-11-05 additional compliance finding and fix scope

**[P0 Build]** Previous native ARM64 inventory bundle from PR34
[run #42092547313](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42092547313)
failed at `sudo cp .../deploy/ROOTFS-PACKAGES.json` because build-image.sh
never copied the rootfs-generated file into deploy. Actual rootfs generator
observed 689 packages, 631 copyright hashes and 58 nulls (not legally
classified). Isolated stacked fix `scripts/export_rootfs_inventory.py`
aims to export the unique final-stage real-rootfs file and verify SHA
before staging. **P0 legal**: investigate the 58 missing notice paths,
all combined GPL/copyleft/firmware sources and original-code provenance;
do not infer lawful redistribution from checksum presence. Future proprietary
feature development requires a separate PRIVATE repo after rights mapping;
connected GitHub app cannot create/set repo visibility, owner action required.

## 2026-11-05 — read-only local web security maintenance

An existing legacy AGPL alpha status webserver security flaw was found:
`webserver.py` had fixed URL allowlisting but followed local file
symlinks and read unbounded static/status bytes. In [Draft PR #43](https://github.com/RIVANOXcom/rivanox-audiohub/pull/43),
the runtime now uses bounded, per-component `O_NOFOLLOW` with
`O_NONBLOCK`, requires ordinary files and caps static bytes at
512 KiB and redacted state JSON at 32 KiB. A native `audit_rootfs.py`
pre-export check refuses symlinked or oversized image web assets.
375 source Python tests PASS [run #42111311812](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42111311812).
Native ARM64 run #42111297565 was started; verify exact source SHA and
native result before claiming shipping readiness. No device-owner
authentication, secure production setup or Pi4 audible playback
acceptance has been implemented. Public AGPL and Model C gates remain.

## Private runtime state writing/read security (after PR #43)

[Draft PR #44](https://github.com/RIVANOXcom/rivanox-audiohub/pull/44):
legacy `runtime.py` predictable `.tmp` local write and unbounded
symlink-following state JSON read replaced with bounded nonlinking
private state reads and randomized exclusive fsynced 0600 file
replacement. The existing native image guard rises 57 -> 58 with
`runtime_private_state_nofollow_atomic`. New negative tests cover
symlink/permission/hardlink/FIFO/large JSON and valid refresh cases.
Verify **source CI and native ARM64** at final SHA before closing this
security issue; never interpret a PASS as legal, hardware or production
ownership acceptance.

## 2026-11-05 — fail-closed cleanup for audio supervisor errors

[Draft PR #45](https://github.com/RIVANOXcom/rivanox-audiohub/pull/45)
fixes `Supervisor.serve()` swallowing unexpected runtime errors
while spawned audio children could continue. A central cleanup helper
stops managed PipeWire children, clears retry state, escalates failed
shutdown to systemd; runtime unit explicitly sets
`KillMode=control-group`. Nine behavioral tests, three rootfs negative
tests and a static service test added; new native image guard target is
59 real checks. Verify actual source CI and native image success, and
document exact final SHA. No confirmed real Pi4/Edifier audio test.

## 2026-11-05: BlueZ one-use trust authorization gate

Draft [PR #46](https://github.com/RIVANOXcom/rivanox-audiohub/pull/46)
fixes historical auto-Trusted behavior for unsolicited paired property
signals and insufficiently gated untrusted services. Only a previously
authorized BlueZ agent device path within 45 seconds and initial unowned
boot window may become newly trusted, after reading true actual Paired
status from BlueZ. Ten pure policy tests + twelve real callback tests,
four rootfs checks added; initial exact code source CI #42124595480
SUCCESS **434/434 tests**. New native image guard count target **60**
requires a confirmed native ARM64 run on exact final SHA. Human owner
claiming and physical pairing acceptance remain separate P0 work.

## BlueZ finite Pairable/DiscoverableTimeout (PR #46 follow-up)

Initial image had unlimited `DiscoverableTimeout=0`. Upstream BlueZ
confirms zero disables timer; `PairableTimeout=0` also unlimited. PR46
sets both to `BOOT_WINDOW=600`, starts from closed mode, and uses a
boot-relative deadline so agent restarts cannot reopen a fresh full
600-second interval. Added 3 static and 4 rootfs tests; code SHA
`0852894bde8504606cfdc32252a3c5c075c5771a` source run
42125422399 SUCCESS **441 tests**. Current native rootfs target **61**
requires exact final build; no physical Bluetooth or owner-claiming pass.

## 2026-11-06: bounded real PipeWire snapshots — Draft PR #47

The existing audio runtime and offline manual hardware preflight both invoked `subprocess.run(capture_output=True)` on `pw-dump`, which could allocate arbitrarily large output on a RAM-constrained Pi. New helper `src/audiohub/process_capture.py` enforces a **4MiB stdout cap** with 64KiB streaming reads, subprocess timeout, no shell and process-group cleanup; stderr is not collected. Both `runtime.run()` and `hardware_preflight.probe()` use it. Discovery rejects graph snapshots over 4MiB/8192 objects. Added live-process, parser and rootfs tests; source-rights ledger now 81 pending files. Image guard `pipewire_stdout_bounded_no_shell` raises total target **61 -> 62** after real native validation. Current public AGPL stays unchanged, future Model C remains ineffective. See [PR #47](https://github.com/RIVANOXcom/rivanox-audiohub/pull/47) and canonical section O.

## 2026-11-06 — offline Pi4/Edifier operator hardware observation harness, Draft PR #48

In [PR #48](https://github.com/RIVANOXcom/rivanox-audiohub/pull/48), added local-console `python3 -m audiohub.manual_acceptance` to convert incomplete hardware acceptance into six precise operator-only yes/no/skip observations after a safe topology preflight. No real audio generation, sockets, pairing, file writes or raw identifiers. **Every report is unverified**, even when all answers are affirmative: hardware, owner, redistribution, future Model C and release flags are always false. Developer [runbook](HARDWARE-OBSERVATION-RUNBOOK.md) explains how to execute manually on an isolated Pi4 and when to skip. Adds 17 unit tests + four image guard tests, source-rights ledger **83** files, native guard target **63** if final CI passes. Physical Pi4/Edifier issue #2 and owner/legal issues still open.

### 2026-11-06 correction: real native package guard count

PR47 ARM64 [#42180343356](https://github.com/RIVANOXcom/rivanox-audiohub/actions/runs/42180343356) completed **63/63** guards, not 62, because `process_capture.py` itself is a new mandatory installed source file. PR48 target is **65** (manual_acceptance.py + its separate nonapproval check), not 63. Source CI PR48 #42181382213 successful 481 tests, real native PR48 must still be checked after final docs commit.

## 2026-11-06: reject conflicting PipeWire audio routing metadata — Draft PR #49

The legacy source enumerator silently accepted first duplicate Bluetooth source MAC and last duplicate virtual sink name. A forged/malformed PipeWire snapshot could select an unexpected capture or playback node. New [Draft PR #49](https://github.com/RIVANOXcom/rivanox-audiohub/pull/49) adds fail-closed duplicate global Node ID check, returns no EQ sinks when any virtual sink name is ambiguous (existing supervisor terminates current routes), drops only colliding Bluetooth source addresses while preserving independent sources, makes graph-link and hardware preflight observations fail on duplicated IDs, and gracefully ignores malformed nonstring names. 19 new source+rootfs tests, dedicated image audit guard, required actual count **66** (parent PR48 65 verified). First source CI #42200344244 SUCCESS 500 tests at SHA `27d13828011a50fff9cd7b664a508e2ffe76ce89`; exact final SHA image validation pending. No actual Edifier playback acceptance or license change.

## 2026-11-06 — defend privileged offline diagnostic against symlinked status directory (PR #50)

Root-owned `firstboot_diag._read_runtime` previously nofollow-protected the final JSON file but did not validate symlinked parent directory components or private modes. Draft [PR #50](https://github.com/RIVANOXcom/rivanox-audiohub/pull/50) implements per-component O_DIRECTORY|O_NOFOLLOW traversal and verifies last directory/file owner UID, 0700-style/0600-style privacy, hardlink count and existing 4KiB maximum status size; stale on unsafe. Adds 8 runtime and 4 real-image negative tests; new image guard target **67** if parent PR49 native 66 verified. Source CI #42201349549 SUCCESS 512 tests at code SHA `a362b1630e6001478634d2c1f4f6bfde9814a007`. Physical hardware and legal/owner rights remain open; no main merge or Release.

## 2026-11-06: PR #51 caps manual laptop UDP receiver health-check stdout

After the live supervisor/hardware preflight were bounded in PR47, the **manual-only unsafe LAN test receiver** `src/audiohub/network_laptop.py` still buffered unlimited `pw-dump` and `wpctl set-default` output in each periodic health check. [Draft PR #51](https://github.com/RIVANOXcom/rivanox-audiohub/pull/51) reuses the shared 4MiB/5-second/no-shell/no-stderr bounded process capture for both commands. No source/run can enable UDP automatically; the existing explicit unsafe opt-in and private IPv4 bind requirement are preserved. Six focused new receiver tests, four synthetic image tests, dedicated rootfs guard `manual_laptop_pipewire_capture_bounded` target **68** (parent PR50 native 67 confirmed). Source CI #42208006876 **SUCCESS 522 tests** at code SHA `a4872f0bd66f38e48c1fe24a9f23304d68f76ced`, later exact-head source/native required. Existing copyright/legal/owner and physical hardware acceptance remain open. Canonical section S.

## 2026-11-06: bounded status HTTP clients, private request logs — Draft PR #52

[PR #52](https://github.com/RIVANOXcom/rivanox-audiohub/pull/52) fixes unbounded Python ThreadingHTTPServer per-connection worker spawning and raw request-path logging in an unauthenticated, **loopback-by-default** alpha status preview. BoundedStatusHTTPServer uses at most 8 concurrent workers, backlog 8, 5s socket read timeout and closes excess sockets, releases permits on normal and failed requests; Handler.log_message discards raw URLs, tokens and request strings rather than journaling them. Static/API GET allowlist and rejected POST mutations unchanged; unsafe LAN access remains explicit manual only. Nine new no-socket source tests, four rootfs guard tests; expected image count **69** after parent PR51 68. Source run #42209328344 SUCCESS 535 tests on initial code SHA; exact source/native on final docs HEAD required. See PAPA canonical section T. No owner authentication, redistribution permission or physical Edifier acceptance.

## 2026-11-06: web status runtime must be private and owner-controlled — PR53

Draft [PR53](https://github.com/RIVANOXcom/rivanox-audiohub/pull/53) adds effective-UID private ownership checks to the runtime JSON status reader (file and parent directory 0700/0600-style, single hardlink), preserving the existing path nofollow/32KiB bounded read. On invalid or publicly readable status, the read-only API reports stale and false health. Static HTML/JS files intentionally stay accessible as 0644. Eight unit, four new rootfs tests, image guard target **70** after PR52 expected 69. Initial source run #42210517166 PASS **547 tests** at code SHA `2206e81d527afc6ce3a9c1a6c813f447b9556e2b`, actual ARM64 pending. Same 83 source rights files with no rights approval. Canonical section U.
