# Development status

## Offline music-library health and media compatibility guide (unverified alpha)

The installed `audiohub-music --library-health` command now diagnoses
an empty or imported private WAV collection without touching PipeWire or
playing sound. It counts compatible PCM16 WAVs, unsupported WAV format,
damaged/unreadable WAV headers, linked/oversized/unsafe or hidden WAVs,
and alternate audio formats (MP3/FLAC/etc.), with **anonymous bounded
counts only** and private offline correction hints. It detects more
than 40 playable WAVs rather than presenting an incomplete album.
All mixed options including `--show-titles` and PLAY are rejected;
the source CLI and actual native Pi4 launcher have dedicated
tests and pristine-SD chroot smoke. No filenames, paths, metadata,
network, music writes, conversions, Bluetooth, owner or mixer state
are exposed or changed. No real Pi4/Edifier sound has been accepted.

## One-step correction of pending WAV playback-plan mistakes (unverified alpha)

Within the explicitly consented, unprivileged local terminal music
session, `b` now reverses **one last actual pending-plan edit**:
delete a slot, move a slot to NEXT, undo/remove last, append, replace
next or clear all. The previous anonymous bounded queue and stop-after
policy return without cutting or restarting the current owned player.
Invalid/empty/no-op edits do not replace the last valid undo. Any
explicit `e`/`g` stop-policy action and every natural or navigated
transition to another WAV clear the undo snapshot; no cross-track
resurrection, persistent file, history stack, background player,
routing/gain/network/privacy/privilege changes. The pre-existing `z`
continues to **remove the last pending choice**; `b` specifically
restores the prior queue after an edit. Includes native launcher help
and precise local music guide. Hardware unverified, internal Pi4
operator TEST only.

## Version-bound old SD to replacement SD data review (development alpha)

A new, operator-initiated local `audiohub-presets-transfer review-swap
BACKUP OLD_MUSIC OLD_CONFIG EXPECTED_SOURCE_SHA40` now composes three
**existing** read-only checks into one actionable human handoff:
the root-owned installed image source SHA must match the exact reviewed
Git commit, the real old-SD WAV/EQ/inactive-profile data must match
the independent archive, and the new SD must be scanned for remaining
data gaps or conflicts. A fully matched destination additionally runs
the existing full `check-new` checksum verification; missing data
gets a clear manual-restore-needed status, conflicts cause STOP.
It never mounts either SD, copies WAVs, applies EQ, starts playback,
changes owner settings or performs OS updates. The operator must
have separately and explicitly authorized the spare SD, mounted old
SD READ-ONLY and retained original SD and independent archive for
physical rollback. Exit codes 0 = only saved-data equality verified,
1 = restore needed, 2 = conflict/unsafe/mismatch; NO hardware or
release GO. See [preset transfer](PRESET-TRANSFER.md).

## Verify an actual downloaded Pi4 image ZIP before human-authorized flash

The existing offline release preflight script now supports explicit
`--zip` plus expected provider ZIP SHA256 and exact source SHA256
parameters. It refuses the wrong ZIP before any extraction, checks
only the four legacy or five current allowlisted nonsecret preview
entries without traversal, links, duplicates or oversized members, temporarily extracts to an
isolated folder, and reuses existing image SHA256/XZ/manifest and rootfs
package inventory auditing. This reduces operator mistakes when
several expiring GitHub Actions archives have identical display names.
Success still means INTERNAL UNVERIFIED ALPHA only; no flash or SD
mutation is performed, and production/legal/hardware GO remains blocked.
See [release distribution](RELEASE-DISTRIBUTION.md).


**Status:** Alpha / pre-release. No verified ready-to-flash **production** Pi4 image has been published or approved by an operator. Real **S2 ARM64 operator-only test ZIPs** have been built in GitHub Actions; always select the most recent exact-source completed native run via [active Draft PR304](https://github.com/RIVANOXcom/rivanox-audiohub/pull/304), not historical test run IDs. The current bundle includes the SHA-bound offline viewer. **No real Pi4/Edifier playback, secure initial ownership, safe shutdown or production Release is verified.**

## Offline SD report identifies the actual test image build (unverified alpha)

The existing boot-partition `AUDIOHUB-TEST-REPORT.json` now includes
strictly checked nonsecret `image_identity` fields: immutable source
commit, pinned Pi-gen revision and optional native CI run ID. This
allows physical observations from different spare-SD test images to
be traced to GitHub code and the exact native build even without
Wi-Fi, screen, SSH or remote access. The image builder rejects
dirty tracked source and a GitHub checkout SHA mismatch, embeds a
root-owned read-only metadata file, and the actual ARM64 rootfs audit
checks its structure. Missing, symlinked, writable, ambiguous or
misleading identity metadata yields `unavailable`, never a guessed
version. An SD report is not signed or a secure boot attestation;
physical sound and legal/ownership/production acceptance remain open.

## End naturally after all explicitly queued WAVs (unverified alpha)

A trusted unprivileged Pi4 operator may now press `g` **after**
planning one or more upcoming WAVs to play the current song and each
planned song naturally, then STOP before the ordinary automatic
sequence or repeat begins. `g` toggles; attempting to arm on an
empty future queue refuses without altering playback. The mode is
visible in anonymous status and queue views. New `aN` appended during
the last planned song extends the end; a later `e` supersedes with
end-after-current. Explicit clear-all, removing the final upcoming
choice, or direct navigation cancels the plan's stop policy; `q`,
session deadline and any actual player failure take priority. Only
volatile local bounded numbers are affected; no extra player,
automatic initial PLAY, route/gain/SD/network or security changes.
Hardware audio unverified; internal operator TEST only.

## Edit and prioritize private pending queue slots (unverified alpha)

Within a trusted, explicitly consented local WAV session, the
operator may now see numbered pending positions in `s` and `l`, remove
any one with `d1`–`d8`, or move any one to NEXT with `f1`–`f8`,
without cutting the current player. These commands target *pending
positions*, not the selected WAV track numbers used by `kN` and
`aN`. Remaining order stays stable; impossible/empty positions
do nothing. The bounded maximum stays eight. No private names,
filesystem, gain, route, owner credentials, network interface,
automatic first playback or operator session deadline changes.
Unverified hardware alpha; manual operator test only.

## Bounded private multi-track queue (unverified alpha)

The trusted interactive Pi4 WAV player can now schedule **up to eight**
following numbered selected WAVs without interrupting the current owned
player. `k1`–`k8` replaces the pending plan with one chosen NEXT WAV;
`a1`–`a8` appends additional numbered choices in order; `z` undoes
the most recent choice and `k0` clears the full pending plan. The
anonymous status/queue views show order, never titles, paths or devices.
Only natural completion consumes one deferred choice at a time,
ahead of the ordinary repeat/order policy. Ending after current clears
the pending plan, while appending after an end request explicitly
disarms it. Direct navigation, stop, deadline and true player failure
take precedence. Maximum pending count eight; duplicates allowed;
no storage, extra audio player, automatic PLAY, mixer/network or
permission changes. This remains an unverified operator TEST alpha.

## Schedule an existing private WAV as next without cutting current (unverified alpha)

Within the already operator-authorized local Pi4 WAV playback session,
the new `k1`–`k8` commands queue **one of the previously selected
anonymous WAV tracks** to start after the current owned player finishes
naturally, with no interruption or restart. `k0` cancels it. `s`
status and `l` queue show only the track number, never filenames.
This one-shot next override takes precedence over the ordinary order
or repeat mode once. A later `e` clears queued next; selecting a
queued-next song after `e` visibly disarms end-after-current. Manual
`n`/`p`/`r`/number jumps clear the deferred selection, while
immediate `q`, original deadline or real playback error prevent any
subsequent new WAV. No new media file, timer, queue storage, gain,
system mixer change, network, owner/BT/WiFi operation or additional
player is introduced. See [local playback guide](LOCAL-MUSIC-PLAYBACK.md).

## Safe failure reporting and no unintended next WAV after player loss (unverified alpha)

An unexpectedly failed local `pw-cat`/private PipeWire playback now
**stops the trusted interactive session even when a next/previous/replay
or numbered jump was pressed nearly simultaneously**. Ordinary user
navigation/quit cleanly cancels only the owned player (an expected
broken pipe is not treated as a new fault). The fixed anonymous message
guides the operator to check the existing private `audiohub.music`
input and installed player; no automatic retry, default sink fallback,
additional WAV playback or private device/path data is exposed.
The `s` status never shows a running track-time estimate if its owned
playback child is already exited. This closes a reproducible false
progress/hidden failure path without changing routing, mixer, gain,
owner/BT/Wi-Fi or file storage. See [local playback guide](LOCAL-MUSIC-PLAYBACK.md).

## Local WAV session end-after-current-track control (unverified alpha)

The existing unprivileged, operator-started interactive `audiohub-music`
session now accepts `e`+Enter to toggle **end after this track**:
finish the current owned WAV naturally, then exit before any next
track or repeat cycle. The `s` status and `l` anonymous queue reflect
the armed policy, while a second `e` cancels it. Any deliberate
skip/previous/replay/numbered jump disarms with an explicit message;
`q` still stops immediately and the original total session deadline
still cuts off playback on time. This uses the existing player and
local trusted TTY only; no audio fade, timer persistence, private file
disclosure, network command, extra service, global mixer change,
owner BT/WiFi access or hardware certification. See
[operator instructions](LOCAL-MUSIC-PLAYBACK.md).

## Pause-aware local music track time estimates (unverified alpha)

During an explicitly approved unprivileged local WAV playback
session, the existing `s` command now displays a **second anonymous
per-track timing line**. Header-derived WAV duration and monotonic
time since this program observed its own playback child show an
approximate `MM:SS` elapsed/remaining for the selected track.
Time paused with `u` is excluded from the track estimate, while the
existing overall session deadline continues. If no player has
started, progress is explicitly unavailable. Skip/previous/replay/
repeat reset timing naturally for the new owned track. This is
no PCM position, hardware sound proof, extra player, network API,
filename disclosure or persistent session file. See
[operator playback instructions](LOCAL-MUSIC-PLAYBACK.md).

## First-use SD backup preview BEFORE changing cards (unverified alpha)

An operator can now run installed `audiohub-presets-transfer
plan-backup PRIVATE_ARCHIVE OLD_MUSIC OLD_CONFIG` to review an already
read-only mounted old Pi4 SD and existing private archive **without
any writes or COPY/SAVE prompt**. The private report includes supported
WAV count and SHA256 match/missing counts, saved EQ band changes and
inactive profile counts, whether the archive requires separate SAVE,
and the correct existing `backup-guided` or `check-backup` next
action. Legitimately empty WAV collections are supported only in
combined preset migration; unexpected hidden/unsafe/colliding media
or mismatched preset archives fail closed. This is a pre-transfer
review, not a successful backup, owner-data migration, hardware pass
or SD flash. See [safe offline SD guide](PRESET-TRANSFER.md).

## First-SD EQ-only migration with an empty private WAV collection (unverified alpha)

The existing **combined** offline operator `audiohub-presets-transfer
backup-guided` and `restore-guided` now preserve saved EQ bands and
inactive volume profiles even if the validated old Pi4 music directory
is genuinely empty. Both separate private WAV directories must be
safely opened and checked empty on each read-only phase; any mismatched,
unsafe or unexpected WAV blocks the combined guide. No false WAV copy,
auto-import, live mixer update, pairing trust or device ownership
transfer is claimed. Standard WAV-only backup/verification remains
strictly nonempty. Separate SAVE, MERGE, APPLY-EQ confirmations and
post-transfer verification retain the original SD rollback boundary.
See [private transfer guide](PRESET-TRANSFER.md).

## Empty first-boot private WAV library onboarding (unverified alpha)

A new Pi4 alpha test SD deliberately has no licensed music. The
installed `audiohub-music --list` now treats the valid protected
but **empty** directory as a normal, successful, strictly nonplaying
first-use inventory with zero tracks and actionable anonymous steps
for silent `--speaker-check`, separately consented `--speaker-guide`,
existing offline `audiohub-music-transfer --help` and later track
listing. The default interactive album guide exits safely with
instructions before any selection or PLAY when no supported WAVs
exist; explicit track selection/play still refuses an empty queue.
Existing library integrity checks and standalone `--check`
remain strict, so no false music readiness is declared. No new
network interface, auto-import, WAV bundle or default-output fallback.

## First-use guided private WAV album readiness (unverified alpha)

The installed native Pi4 default `audiohub-music` guided album picker
now checks the existing private music input and player tool before
scanning private WAV folders, asking for track selection or any PLAY.
It stops with concrete, redacted recovery hints if either dependency
is missing. The read-only `--list` remains available offline with no
PipeWire requirement, and `--check` reports broader WAV-library
readiness. This does not automatically start playback, certify
hardware, modify routing or handle owner setup; each valid queue still
needs explicit local PLAY. See [operator guidance](LOCAL-MUSIC-PLAYBACK.md).

## Read-only WAV-free first-sound readiness (unverified alpha)

A separate installed `audiohub-music --speaker-check` verifies only
the existing private PipeWire music input and playback tool, so the
operator is no longer incorrectly blocked by an intentionally empty
WAV library before trying the original built-in first-sound sample.
The full or targeted `--speaker-guide` now automatically runs that
same non-playing check once **before** asking for the first PLAY; it
refuses every speaker test if the private sink or player is absent,
with useful local guidance and no automatic fallback.
It provides specific local recovery steps and never plays sound or
opens WAV files. An affirmative software readiness indication is
**not** physical Pi4/Edifier speaker verification or permission to
flash/install or distribute; see [local music guidance](LOCAL-MUSIC-PLAYBACK.md).

## Guided first physical stereo observation (unverified alpha)

The installed Pi4 `audiohub-music --speaker-guide` now guides a local
unprivileged operator through LEFT, RIGHT, BOTH independent original
short stereo tests without a WAV file. Each stage needs fresh uppercase
PLAY consent and a physical CORRECT/WRONG/SILENT/UNSURE observation.
Operators can now use explicit `audiohub-music --speaker-guide right`,
`... left` or `... both` to recheck **only one** corrected channel
without replaying unrelated channels; each has fresh PLAY and local
feedback. The terminal summary is now complete even after STOP,
EOF, Ctrl+C or unknown feedback: prior observations remain visible,
unanswered channels show NO REPORT, untouched channels show NOT TESTED,
and recovery after a previously wrong/silent/uncertain attempt prints
the chronological sequence without claiming a clean hardware PASS.
Nothing is persisted or uploaded.
An unexpected WRONG, SILENT or UNSURE answer now stops automatic
progression. The operator can explicitly RETRY only the same channel
once with a new PLAY consent, or STOP. After two attempts the guide
stops; no later channel is played on its own. The anonymous observations
are displayed only on the local terminal and are not persisted or
promoted to hardware certification. Failures lead to physical USB/Edifier
inspection advice, never an automatic mixer/route/volume change. Actual hardware
and production release remain NO-GO; see
[local stereo operator guide](LOCAL-MUSIC-PLAYBACK.md).

## Manually controlled offline local music source

A new unprivileged Pi4 command plays validated user-provided PCM WAV
through the existing private `audiohub.music` PipeWire sink with
bounded duration and 20% initial stream gain. Preview is default; only
an explicit terminal `--play` triggers playback, Ctrl+C stops; no
network, pairing, permission or mixer changes. A local album picker now lists numbered tracks from one bounded private directory,
permits explicit ordered selection and hides names by default. Source tests and native
Pi4 package checks still do **not** prove actual audible playback.
See [local WAV source playback](LOCAL-MUSIC-PLAYBACK.md).

## Local music playback interactive session

The optional `--play --interactive` flag supports an explicitly
selected local WAV queue with reversible child-only pause/resume,
anonymous overview, previous/replay,
direct numbered jumping, status, next-track and stop commands at
a trusted Pi4 operator terminal. No remote API, permissions,
persistent data or mixer changes. Existing default preview and
direct `--play` remain backward compatible. A fix to the original
player wait also handles long tracks within the configured 30-minute
session instead of failing after a fixed 10-second wait. Actual Pi4
speaker audio and production approval remain unverified.

## Goals

- USB speaker playback using Edifier R600USB where recognized as a USB-audio device
- Phone Bluetooth A2DP input with simple initial pairing and reconnection
- Laptop network audio input
- Third tablet audio input, including a two-Bluetooth-source test and supported alternatives
- Independent gain, mute and three-band EQ per input, plus master volume
- Local-first web UI localized in en/de/es/fr/it
- Self-configuring headless first boot and recoverable network provisioning
- GitHub-hosted reproducible image builds and verified release assets

## Local Bluetooth first-use feedback (still unverified)

A new Pi4 local-console command `python3 -m audiohub.pairing_readiness`
reads the BlueZ system bus without changing the controller or trusting
devices. It explains whether initial experimental pairing appears open,
closed, expired, full, or unexpectedly open. The existing offline first-boot
FAT report now includes an anonymous last pairing-state summary, readable
after shutdown without a connected screen or network. These records do
not authenticate the owner, configure Wi-Fi, or verify Bluetooth audio.
See [read-only Pi4 pairing guide](PI4-BLUETOOTH-FIRST-USE.md).

## Guided Bluetooth recovery observation (still unverified)

The Pi-local manual acceptance module now offers
`--bluetooth-reconnect`. It captures four privacy-bounded operator phases:
one authorized sender, disconnect, reconnect, and an optional two-sender
experiment. Only fresh aggregate runtime counts and fixed yes/no/skip hearing
notes are retained; device identities, addresses and free text are excluded.
The command never pairs devices, changes routes, starts sound, writes files or
opens a network socket. Matching counts and affirmative human notes remain an
unverified observation: audible playback, dual A2DP, hardware acceptance and
release readiness are always false until independent physical review.

Version 2 now attaches only the installed image's fixed source SHA, pi-gen SHA
and CI run ID (or `unavailable`). A separate POSIX-only
`--review-bluetooth-report ABSOLUTE_PATH [--expected-source-sha SHA40]` mode
strictly reads an owner-controlled regular file of at most 8 KiB, rejects
links, duplicate/extra JSON members and inconsistent phases, and recomputes a
compact aggregate summary without returning phase data or identifiers. Exit 0
means canonical input and, when requested, an exact source-SHA match—not an
authenticated report, audible result, hardware pass or release approval.

## New no-network first-boot report viewer

An independent five-language offline HTML viewer allows the operator
to inspect a bounded anonymous Pi4 SD `AUDIOHUB-TEST-REPORT.json` in
a browser on a trusted computer without Python, LAN pairing or
uploading the report. Bundled in the existing Windows portable ALPHA
test workflow. This is not authenticated ownership or hardware GO.

## Status definitions

**Designed** means the architecture has been drafted. **Implemented** means code exists. **CI validated** means automated code-level tests have passed. **Hardware verified** means logs and a repeatable Pi 4 procedure demonstrate it works. **Released** means an image and checksum are available from GitHub Releases.

None of the planned audio feature paths has been marked hardware verified in this repository.

## Release blockers

1. First-boot authentication must not rely on a shared published secret.
2. A bootable image must be built from pinned inputs and pass offline/first-boot checks.
3. Bluetooth A2DP with a real phone must be tested.
4. Simultaneous audio paths, per-source EQ, USB speaker output and recovery must be tested.
5. Legal notices, attribution and applicable EU requirements must be assessed for the distributed artifact.

No release should claim Bluetooth parallelism, zero-setup provisioning or hardware compatibility without evidence.

### Local music guided terminal picker

The optional Pi4 `--guided --library ABSOLUTE_FOLDER` workflow
shows anonymous numbered WAV tracks, accepts an explicitly chosen
bounded sequence and asks for exact uppercase `PLAY` before starting
the existing interactive music session. Local TTY and non-root user
are mandatory; invalid input, cancellation or failed confirmation do
not start playback. This changes no mixer, Bluetooth, owner or service
settings. Real hardware audio and public distribution remain NO-GO.

### Guided WAV album selection shortcuts

The Pi4 offline terminal wizard now offers `ALL` for at most eight
listed WAVs or `SHUFFLE` for a locally random, bounded selection that
fits the existing maximum session duration. It displays the chosen
*anonymous library numbers* before sound. The operator can type
`CHANGE` twice to correct the queue; only exact uppercase `PLAY`
activates the already validated interactive music player. No new
network service, audio route, ownership binding, keys, media files
or persistent playlists were introduced. Real Edifier playback and
public-release gates remain unverified.

### Native Pi4 operator launcher for guided music

A new **unverified test image** installs `/usr/local/bin/audiohub-music`
plus an initially empty `/home/audiohub/PrivateMusic` (0700,
operator-owned). A trusted locally logged-in unprivileged Pi4 operator
can type `audiohub-music` instead of a PYTHONPATH-based Python CLI.
The launcher shows `--help`, allows one optional absolute private
folder, and delegates to the existing guided WAV player with an exact
PLAY confirmation. Native ARM64 installation executes a nonplaying
command smoke and rootfs checks for the installed entrypoint. This
does not add a network controller or guarantee headless phone setup.
No in-place updater or automatic data migration is introduced; spare
SD and separately retained operator music are required for rollback.
Real hardware audio, rights and public release gates remain NO-GO.

### Volatile interactive repeat controls for Pi4 music

The unverified local music wizard now supports the `m` keyboard
command during explicitly started playback. It cycles OFF → TRACK →
ALL → OFF (repeat selected track, repeat reviewed queue or stop
repeating), reflects the mode in anonymous status and queue output,
and honors manual next/previous/quit. The original wall-clock deadline
never resets, including during pause or repeat. Mode is private
in-memory session state; nothing is saved and no new service or audio
route is introduced. Native Pi4/Edifier audible hardware validation,
rootfs copyright compliance and official release GO remain outstanding.

### Manual operator WAV backup/restore for spare-SD testing

The unverified Pi4 alpha now stages an `audiohub-music-transfer` CLI
with explicit `backup` and `restore` to an independently retained,
already mounted and owner-only external directory. A separate uppercase
`COPY` confirmation guards bounded media copying. The source is
preserved, existing files are never replaced, destination WAVs are
owner-only mode 0600 and each copy is checksummed before publication.
No network, OS update, mount, privilege, deletion of user WAVs,
credentials or automatic music migration occurs. Failed operations
may leave completed new copies; manual inspection/rollback is required.
The operator retains the prior SD and independent external storage.
Physical Pi4/Edifier audio and official release gates remain NO-GO.

### Resumable offline WAV migration and read-only confirmation

An unverified operator alpha adds explicit --resume on the existing
manual WAV backup/restore commands. It hashes existing same-name WAVs
and skips only identical single-link private copies. Missing WAVs require
human COPY; unsafe/conflicting WAVs refuse without overwriting or
automatically removing data. New verify-backup and verify-restore
commands check every supported source WAV against its destination
without any writes. This makes an interrupted multi-file migration
retryable, but it is not a full SD, owner, credential, configuration
or OS updater. Real Pi4 audio and public release remain NO-GO.

### Native Pi4 WAV launcher integration and portable audio presets

The experimental image installation fixes a real PR260 delivery gap:
previous installed `audiohub-music-transfer` shell wrapper rejected
the Python-supported `--resume` and `verify-*` commands. The installed
wrapper now forwards valid argument forms, with an actual nonplaying
native ARM64 chroot entrypoint smoke.

An independent unmerged draft adds `audiohub-presets-transfer`: export
three saved EQ curves and up to eight **inactive** custom volume profiles
to exclusive private offline media, inspect without modification,
first-export from a read-only old SD on a newer image, restore a missing
profile catalog only, separately restore saved EQ only if new settings
are neutral with explicit approval and revision guard, and verify
saved EQ/profile parity. No secrets, identities, radio trust, routes,
live volume/mutes, network, automatic PipeWire restarts or OS updates.
Native Pi4 hardware sound and official release remain unverified.

### Conflict-free inactive volume profile migration

The offline operator-only private preset utility now offers a
read-only `plan-profiles` preview, human-confirmed `merge-profiles`
and read-only `verify-merged`. This removes the previous unusable
migration case where the replacement SD already had an existing
catalog: matches are skipped and absent profiles are added without
changing prior names/values or any live audio. Differing same-name
profiles and exceeding the eight-profile limit fail closed.
Default `restore-profiles` remains strict non-overwriting;
`verify-merged` permits extra local profile records without claiming
an exact image mirror, live EQ staging or real speaker verification.

### Combined read-only SD migration readiness

An operator-only integrated check now compares supported WAV copies
and saved EQ plus inactive volume profiles as one manual SD upgrade
workflow. Commands `check-backup ARCHIVE OLD_WAV_DIR OLD_CONFIG_DIR`,
`plan-new ARCHIVE` and `check-new ARCHIVE` are non-writing; they
detect missing/conflicting WAVs and preset states without dumping
personal filenames, identities or changing active sound. Existing
per-action `COPY`, `MERGE`, `APPLY-EQ` approvals and rollback
boundaries are unchanged. Native packaging and physical audio
remain independent, unverified release gates.

### First WAV backup when the original Pi4 SD has no installed CLI

The existing installed operator WAV transfer utility now offers
`backup-old OLD_READONLY_MUSIC PRIVATE_ARCHIVE [--resume]` and
`verify-backup-old OLD_READONLY_MUSIC PRIVATE_ARCHIVE`. Both run on
the new test image, never on or from executable code of the old SD.
Copy requires explicit `COPY`, hashes bounded WAVs, exclusively adds
mode-0600 destination files and preserves old SD source bytes;
verification only reads. This removes the manual first-migration
gap left by the newer `export-old` EQ/profile path and pairs with
`check-backup`/`plan-new`/`check-new`. All privileged mounts and
SD flashing remain outside the tool and owner-authorized only.

### Guided SD archive restoration on a manually booted replacement Pi4

The installed `audiohub-presets-transfer restore-guided PRIVATE_ARCHIVE`
provides an end-to-end operator-facing workflow after offline WAV and
nonsecret preset backups. It reuses the existing combined read-only
`plan-new`, WAV SHA256-validated non-overwriting `--resume`, protected
profile `MERGE`, neutral-only EQ `APPLY-EQ` and final `check-new`.
Conflicting WAV names, profile values/capacity or non-neutral saved EQ
are blocked before writes; three distinct explicit local consents remain
required only for stages that actually change data. Cancellation stops
without secretly rolling back verified files. It transfers no owner
identity/trust/credentials, changes no live audio routing and does not
mount, flash or approve production.

### Operator-guided first old-SD backup with preserved media

`audiohub-presets-transfer backup-guided ARCHIVE OLD_MUSIC OLD_CONFIG`
now combines the earlier independent first WAV backup and saved
preset export from an already separately mounted read-only old SD.
One read-only preflight blocks existing unequal WAVs or preset
snapshots before writes. Distinct COPY and SAVE confirmations control
new files, existing identical WAVs/presets are skipped, cancellation
retains validated partial progress and final combined `check-backup`
verifies WAV SHA256 and the saved EQ/profile snapshot. Neutral EQ
and empty custom profiles are supported by this guide alone. No
owner, wireless, live audio, SD mount, flash, deletion or OS update
is performed; production GO still requires all operator/physical
and legal authorization gates.

### Pi4 local WAV operator launcher options

The existing installed `audiohub-music` now provides a read-only
`--list` of bounded WAV metadata with filenames hidden by default;
`--minutes 1..30` to choose a bounded session before PLAY;
and strictly allowlisted `--level quiet|soft|normal` (0.05/0.10/0.20
per owned pw-cat stream, no louder-than-default boost), propagated
through guided selection, navigation and repeat. The chosen
level is reviewed before exact PLAY, never changes PipeWire global
levels or active mixer/other sources, and is never persisted.
`--show-titles` is separate local explicit opt-in. Native chroot
smoke exercises installed list mode and rejects out-of-range flags.
No physical Edifier/loudness measurement, 2BT+LAN, or production GO.

### Read-only Pi4 local-music start prerequisites

The installed `audiohub-music --check` inspects bounded private WAV
format/count, the exact existing `audiohub.music` PipeWire input,
and `pw-cat` tool presence independently with safe per-prerequisite
guidance; 0 only if all are present, otherwise 2. No audio is played
and no route, volume, EQ, permission, wireless, service or source file
is modified. Native chroot tests this installed command in a
deliberately empty library. This is not verification of physical
Edifier sound, 2BT+LAN or production acceptance.

### Pi4 operator stereo-channel music mode

The existing music launcher accepts `--channel both|left|right`.
LEFT/RIGHT silence only opposite interleaved 16-bit PCM side of
a stereo WAV in bounded memory chunks, without touching the on-disk
file or amplifying remaining channel data. Mono files are rejected
before player spawn. The selection is displayed before exact PLAY
and retained only within that local session across skip/replay/repeat.
--check and --list remain non-playing without channel options.
No global mixer/EQ, other sources, wireless/owner, output routes or
device state are changed. This is not a verified Edifier physical
left/right test or a production release.

### Original no-WAV local Pi4 stereo diagnostic

The existing installed operator-only `audiohub-music --speaker-test`
now allows a first hardware sound trial with no licensed/private WAV
file provisioned. Synthesizes 2.1 s of original LEFT / RIGHT / BOTH
440-Hz stereo PCM16 in bounded RAM, 10ms fades and silence gaps,
peak <=655/32767, private pw-cat gain fixed to quiet 0.05. Requires
unprivileged local input/output TTY, exclusive command and exact
uppercase PLAY before any PipeWire player is spawned. Private
audiohub.music sink only, bounded deadline, cleanup of owned child;
no file, mixer, global gain, EQ, routing, device rights, credential,
network, SD or source change. Native chroot tests fail-closed no-TTY
behavior. Physical USB/Edifier stereo, amplifier SPL, 2BT+LAN and
production acceptance remain unverified; test image only.

### Repeatable original no-WAV Pi4 side playback

The installed audiohub-music --speaker-test [left|right|both]
preserves the original 2.1s LEFT/RIGHT/BOTH sequence by default,
and now permits 3x repeated 0.5s pulses of one selected channel,
with 0.2s silence after each pulse. The fixed private sink, quiet
0.05 stream gain and <=655/32767 sample peak stay unchanged.
A fresh uppercase PLAY is required on every local unprivileged
TTY invocation. Invalid flags and modes refuse before player spawn;
no WAV, SD/file writes, mixer/EQ/route/owner/network changes or
automatic hardware PASS. Real physical Edifier speakers, 2BT+LAN
and production still await separate operator acceptance.
