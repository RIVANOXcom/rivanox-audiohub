# SPDX-License-Identifier: AGPL-3.0-only
"""Interactive OFFLINE hardware observation checklist, not a product signoff.

Interactive modes run on the Pi's local console after connecting the real
USB Edifier. A separate POSIX mode reviews one strict local report offline.
The module never plays audio, pairs devices, writes files, or opens a network
socket. Operator free text is NOT retained; output has no device identifiers.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat
import sys

from .hardware_preflight import probe

SCHEMA = "rivanox-audiohub-manual-hardware-observation/1"
GATES = (
    ("speaker_audible", "Did you personally hear audio from Edifier USB speakers?"),
    ("three_simultaneous_sources", "Did all three independent inputs play together?"),
    ("per_channel_isolation", "Did per-input mute/EQ affect only the selected input?"),
    ("usb_unplug_failsafe", "Did removing USB audio stop all active sound routes?"),
    ("mix_clipping", "Did the mixed output avoid obvious clipping at test volume?"),
    ("endurance_24h", "Did a separate uninterrupted 24-hour endurance test pass?"),
)
CHOICES = {"y": "observed", "yes": "observed",
           "n": "failed", "no": "failed",
           "s": "not_tested", "skip": "not_tested", "": "not_tested"}
MAX_INPUT_ATTEMPTS = 3

BLUETOOTH_SCHEMA = "rivanox-audiohub-bluetooth-reconnect-observation/2"
BLUETOOTH_REVIEW_SCHEMA = "rivanox-audiohub-bluetooth-reconnect-review/1"
MAX_BLUETOOTH_REPORT_BYTES = 8 * 1024
MAX_BLUETOOTH_JSON_DEPTH = 8
MAX_BLUETOOTH_JSON_VALUES = 256
_SOURCE_SHA = re.compile(r"[0-9a-f]{40}")
BLUETOOTH_PHASES = (
    (
        "primary_connected",
        "Start low-volume audio from one already authorized Bluetooth sender",
        "Did you personally hear the expected primary Bluetooth audio?",
    ),
    (
        "primary_disconnected",
        "Disconnect that sender and wait for AudioHub status to update",
        "Did the Bluetooth audio stop as expected?",
    ),
    (
        "primary_reconnected",
        "Reconnect the same authorized sender and restart low-volume audio",
        "Did the expected primary Bluetooth audio return?",
    ),
    (
        "dual_connected",
        "If separately authorized, start a second Bluetooth sender at low volume",
        "Did you personally hear both Bluetooth sources at the same time?",
    ),
)
_BLUETOOTH_EXPECTED_COUNTS = {
    "primary_connected": (1, 1),
    "primary_disconnected": (0, 0),
    "primary_reconnected": (1, 1),
    "dual_connected": (2, 2),
}
_BLUETOOTH_SNAPSHOT_FIELDS = (
    "runtime_status",
    "usb_audio_route_ready",
    "source_route_policy_valid",
    "virtual_audio_channels",
    "bluetooth_audio_sources",
    "active_audio_routes",
    "route_start_failures",
    "output_switch_failures",
)


def _answer(prompt, message):
    """Accept only fixed yes/no/skip tokens; never copy arbitrary input."""
    for _ in range(MAX_INPUT_ATTEMPTS):
        try:
            entered = prompt(message + " [yes/no/skip]: ")
        except (EOFError, KeyboardInterrupt):
            return "not_tested"
        if type(entered) is not str:
            return "not_tested"
        normalized = entered.strip().lower()
        if normalized in CHOICES:
            return CHOICES[normalized]
    return "not_tested"


def _phase_action(prompt, message):
    """Return one fixed action without retaining arbitrary operator input."""
    for _ in range(MAX_INPUT_ATTEMPTS):
        try:
            entered = prompt(message + " [capture/skip/stop]: ")
        except (EOFError, KeyboardInterrupt):
            return "stop"
        if type(entered) is not str:
            return "stop"
        normalized = entered.strip().lower()
        if normalized in ("capture", "skip", "stop"):
            return normalized
    return "skip"


def _empty_bluetooth_snapshot(status="unavailable_or_stale"):
    return {
        "runtime_status": status,
        "usb_audio_route_ready": None,
        "source_route_policy_valid": None,
        "virtual_audio_channels": None,
        "bluetooth_audio_sources": None,
        "active_audio_routes": None,
        "route_start_failures": None,
        "output_switch_failures": None,
    }


def _safe_bluetooth_snapshot(report):
    """Keep only bounded aggregate runtime facts, never device identifiers."""
    if type(report) is not dict or report.get("runtime_status") != "recent":
        return _empty_bluetooth_snapshot()
    if (type(report.get("usb_audio_route_ready")) is not bool
            or type(report.get("source_route_policy_valid")) is not bool):
        return _empty_bluetooth_snapshot()
    bounds = {
        "virtual_audio_channels": 3,
        "bluetooth_audio_sources": 2,
        "active_audio_routes": 2,
        "route_start_failures": 999,
        "output_switch_failures": 999,
    }
    for field, upper in bounds.items():
        value = report.get(field)
        if type(value) is not int or not 0 <= value <= upper:
            return _empty_bluetooth_snapshot()
    return {field: report[field] for field in _BLUETOOTH_SNAPSHOT_FIELDS}


def _bluetooth_phase_result(phase, report=None, sound="not_tested", *, skipped=False):
    if phase not in _BLUETOOTH_EXPECTED_COUNTS:
        raise ValueError("Unsupported Bluetooth observation phase")
    if sound not in ("observed", "failed", "not_tested"):
        raise ValueError("Unsupported fixed sound observation")
    if skipped and sound != "not_tested":
        raise ValueError("An untested phase cannot contain a sound observation")
    snapshot = (_empty_bluetooth_snapshot("not_tested") if skipped
                else _safe_bluetooth_snapshot(report))
    expected_sources, expected_routes = _BLUETOOTH_EXPECTED_COUNTS[phase]
    condition = (
        not skipped
        and snapshot["runtime_status"] == "recent"
        and snapshot["usb_audio_route_ready"] is True
        and snapshot["source_route_policy_valid"] is True
        and snapshot["virtual_audio_channels"] == 3
        and snapshot["bluetooth_audio_sources"] == expected_sources
        and snapshot["active_audio_routes"] == expected_routes
    )
    return {
        "capture": "not_tested" if skipped else snapshot["runtime_status"],
        "expected_bluetooth_sources": expected_sources,
        "expected_active_routes": expected_routes,
        "software_condition_observed": condition,
        "operator_sound_observation": sound,
        "runtime": snapshot,
    }


def _counter_delta(phases, field):
    values = [
        phases[name]["runtime"][field]
        for name, _, _ in BLUETOOTH_PHASES
        if type(phases[name]["runtime"][field]) is int
    ]
    if (len(values) != len(BLUETOOTH_PHASES)
            or any(current > following
                   for current, following in zip(values, values[1:]))):
        return None
    return values[-1] - values[0]


def _strict_json_equal(left, right):
    """Compare JSON-shaped values without Python's bool/int aliasing."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (set(left) == set(right)
                and all(_strict_json_equal(left[key], right[key])
                        for key in left))
    if type(left) is list:
        return (len(left) == len(right)
                and all(_strict_json_equal(a, b)
                        for a, b in zip(left, right)))
    return left == right


def _safe_image_identity(value):
    """Keep only fixed, non-secret build provenance; never infer a build."""
    if type(value) is not dict:
        return {"status": "unavailable"}
    if set(value) == {"status"} and value["status"] == "unavailable":
        return {"status": "unavailable"}
    if (set(value) != {"status", "source_sha", "pi_gen_sha", "ci_run_id"}
            or value.get("status") != "embedded_unverified_alpha"
            or any(type(value.get(field)) is not str
                   or _SOURCE_SHA.fullmatch(value[field]) is None
                   for field in ("source_sha", "pi_gen_sha"))
            or (value.get("ci_run_id") is not None
                and (type(value["ci_run_id"]) is not int
                     or not 0 < value["ci_run_id"] < 10**20))):
        return {"status": "unavailable"}
    return {
        "status": "embedded_unverified_alpha",
        "source_sha": value["source_sha"],
        "pi_gen_sha": value["pi_gen_sha"],
        "ci_run_id": value["ci_run_id"],
    }


def build_bluetooth_observation(phases, *, stopped_early=False,
                                image_identity=None):
    """Build a privacy-bounded report that can never certify hardware."""
    if type(stopped_early) is not bool:
        raise ValueError("Invalid Bluetooth session outcome")
    expected_names = {name for name, _, _ in BLUETOOTH_PHASES}
    if type(phases) is not dict or set(phases) != expected_names:
        raise ValueError("Incomplete Bluetooth observation phases")
    for name in expected_names:
        phase = phases[name]
        if (type(phase) is not dict
                or set(phase) != {
                    "capture", "expected_bluetooth_sources",
                    "expected_active_routes", "software_condition_observed",
                    "operator_sound_observation", "runtime",
                }
                or not _strict_json_equal(phase, _bluetooth_phase_result(
                    name,
                    phase["runtime"],
                    phase["operator_sound_observation"],
                    skipped=phase["capture"] == "not_tested",
                ))):
            raise ValueError("Invalid Bluetooth observation phase")
    ordered_captures = [
        phases[name]["capture"] for name, _, _ in BLUETOOTH_PHASES
    ]
    if stopped_early:
        trailing_untested = 0
        for capture in reversed(ordered_captures):
            if capture != "not_tested":
                break
            trailing_untested += 1
        if trailing_untested == 0:
            raise ValueError("Stopped Bluetooth session has no untested suffix")
    phase_conditions = all(
        phases[name]["software_condition_observed"] for name in expected_names
    )
    route_failure_delta = _counter_delta(phases, "route_start_failures")
    output_failure_delta = _counter_delta(phases, "output_switch_failures")
    failure_counters_unchanged = (
        route_failure_delta == 0 and output_failure_delta == 0
    )
    return {
        "schema": BLUETOOTH_SCHEMA,
        "classification": "UNVERIFIED_ALPHA_OPERATOR_OBSERVATION_ONLY",
        "session_outcome": "stopped" if stopped_early else "completed",
        "image_identity": _safe_image_identity(image_identity),
        "phases": phases,
        "all_phase_count_conditions_observed": phase_conditions,
        "failure_counters_unchanged": failure_counters_unchanged,
        "all_software_conditions_observed": (
            phase_conditions and failure_counters_unchanged
        ),
        "all_operator_sound_observations_observed": all(
            phases[name]["operator_sound_observation"] == "observed"
            for name in expected_names
        ),
        "route_start_failure_counter_delta": route_failure_delta,
        "output_switch_failure_counter_delta": output_failure_delta,
        "read_only": True,
        "persisted": False,
        "owner_authenticated": False,
        "wifi_owner_security": "unverified",
        "legal_redistribution_approved": False,
        "model_c_license_effective": False,
        "audible_playback_verified": False,
        "dual_a2dp_verified": False,
        "hardware_accepted": False,
        "release_ready": False,
    }


def observe_bluetooth(*, read_status, read_identity=None, ask=input):
    """Guide four explicit local phases without pairing or changing routes."""
    phases = {}
    stopped = False
    for name, instruction, sound_question in BLUETOOTH_PHASES:
        if stopped:
            phases[name] = _bluetooth_phase_result(name, skipped=True)
            continue
        action = _phase_action(ask, instruction)
        if action == "stop":
            stopped = True
            phases[name] = _bluetooth_phase_result(name, skipped=True)
            continue
        if action == "skip":
            phases[name] = _bluetooth_phase_result(name, skipped=True)
            continue
        try:
            status = read_status()
        except (OSError, ValueError, TypeError):
            status = None
        phases[name] = _bluetooth_phase_result(
            name, status, _answer(ask, sound_question)
        )
    try:
        identity = read_identity() if read_identity is not None else None
    except (ImportError, OSError, TypeError, ValueError):
        identity = None
    return build_bluetooth_observation(
        phases, stopped_early=stopped, image_identity=identity
    )


def _read_local_runtime_status():
    """Read the existing private runtime status on Pi; never query BlueZ."""
    if os.name != "posix" or not hasattr(os, "getuid"):
        return None
    from .firstboot_diag import sample
    user_id = os.getuid()
    path = Path("/run/user") / str(user_id) / "audiohub/runtime-status.json"
    return sample(path, user_id)


def _read_local_image_identity():
    """Read fixed image provenance on the Pi, never a hardware signature."""
    if os.name != "posix":
        return None
    from .firstboot_diag import read_image_identity
    return read_image_identity()


def bluetooth_main(*, read_status=_read_local_runtime_status,
                   read_identity=_read_local_image_identity,
                   ask=input, output=print):
    result = observe_bluetooth(
        read_status=read_status, read_identity=read_identity, ask=ask
    )
    output(json.dumps(result, sort_keys=True, separators=(",", ":")))
    # Exit 0 means the bounded observation report was produced, not that any
    # source, sound, reconnect, hardware or release requirement passed.
    return 0


def _unique_bluetooth_json_object(pairs):
    """Reject duplicate members at every JSON depth."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate Bluetooth report member")
        result[key] = value
    return result


def _reject_bluetooth_json_number(_value):
    raise ValueError("Unsupported Bluetooth report number")


def _bounded_bluetooth_json_int(value):
    if len(value.lstrip("-")) > 20:
        raise ValueError("Oversized Bluetooth report integer")
    return int(value)


def _bounded_bluetooth_json_shape(value):
    todo = [(value, 1)]
    seen = 0
    while todo:
        item, depth = todo.pop()
        seen += 1
        if depth > MAX_BLUETOOTH_JSON_DEPTH or seen > MAX_BLUETOOTH_JSON_VALUES:
            raise ValueError("Bluetooth report JSON is too complex")
        if type(item) is dict:
            todo.extend((child, depth + 1) for child in item.values())
        elif type(item) is list:
            todo.extend((child, depth + 1) for child in item)


def _decode_bluetooth_observation(raw):
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BLUETOOTH_REPORT_BYTES:
        raise ValueError("Invalid Bluetooth observation report")
    try:
        report = json.loads(
            raw.decode("ascii"),
            object_pairs_hook=_unique_bluetooth_json_object,
            parse_constant=_reject_bluetooth_json_number,
            parse_float=_reject_bluetooth_json_number,
            parse_int=_bounded_bluetooth_json_int,
        )
        _bounded_bluetooth_json_shape(report)
    except (UnicodeError, ValueError, RecursionError):
        raise ValueError("Invalid Bluetooth observation report") from None
    if type(report) is not dict:
        raise ValueError("Invalid Bluetooth observation report")
    return report


def _file_identity(metadata):
    return (
        metadata.st_dev,
        metadata.st_ino,
        metadata.st_mode,
        metadata.st_nlink,
        metadata.st_size,
        metadata.st_mtime_ns,
        metadata.st_ctime_ns,
    )


def load_bluetooth_observation(path):
    """Read one private POSIX report without following path components.

    The copied report remains unauthenticated input. Windows and other
    platforms fail closed instead of silently weakening no-follow checks.
    """
    if os.name != "posix" or not hasattr(os, "geteuid"):
        raise ValueError("Bluetooth report import unavailable")
    try:
        path = Path(path)
    except (TypeError, ValueError):
        raise ValueError("Invalid Bluetooth observation report") from None
    if (not path.is_absolute() or path.anchor != "/"
            or ".." in path.parts or not path.name
            or path.name in (".", "..")):
        raise ValueError("Invalid Bluetooth observation report")
    dirfd = None
    filefd = None
    try:
        directory_flags = (
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        )
        dirfd = os.open("/", directory_flags)
        for component in path.parent.parts[1:]:
            if not component or component in (".", ".."):
                raise ValueError("Invalid Bluetooth observation report")
            nextfd = os.open(component, directory_flags, dir_fd=dirfd)
            os.close(dirfd)
            dirfd = nextfd
        filefd = os.open(
            path.name,
            os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=dirfd,
        )
        before = os.fstat(filefd)
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                or before.st_uid != os.geteuid()
                or stat.S_IMODE(before.st_mode) & 0o022
                or not 0 < before.st_size <= MAX_BLUETOOTH_REPORT_BYTES):
            raise ValueError("Invalid Bluetooth observation report")
        chunks = []
        remaining = MAX_BLUETOOTH_REPORT_BYTES + 1
        while remaining:
            chunk = os.read(filefd, remaining)
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        raw = b"".join(chunks)
        after = os.fstat(filefd)
        entry = os.stat(path.name, dir_fd=dirfd, follow_symlinks=False)
        if (_file_identity(before) != _file_identity(after)
                or _file_identity(before) != _file_identity(entry)
                or len(raw) != before.st_size):
            raise ValueError("Invalid Bluetooth observation report")
        return _decode_bluetooth_observation(raw)
    except (OSError, TypeError, ValueError):
        raise ValueError("Invalid Bluetooth observation report") from None
    finally:
        if filefd is not None:
            os.close(filefd)
        if dirfd is not None:
            os.close(dirfd)


def _valid_source_sha(value):
    return type(value) is str and _SOURCE_SHA.fullmatch(value) is not None


def _bluetooth_review_summary(report=None, *, expected_source_sha=None):
    valid = report is not None
    identity = report["image_identity"] if valid else {"status": "unavailable"}
    embedded = identity["status"] == "embedded_unverified_alpha"
    source_sha = identity["source_sha"] if embedded else None
    source_matches = (
        None if expected_source_sha is None
        else valid and source_sha == expected_source_sha
    )
    return {
        "schema": BLUETOOTH_REVIEW_SCHEMA,
        "classification": "UNVERIFIED_OFFLINE_REVIEW_ONLY",
        "source_report_schema": report["schema"] if valid else None,
        "canonical_report_valid": valid,
        "image_identity_status": identity["status"],
        "source_sha": source_sha,
        "pi_gen_sha": identity["pi_gen_sha"] if embedded else None,
        "ci_run_id": identity["ci_run_id"] if embedded else None,
        "expected_source_sha": expected_source_sha,
        "source_matches_expected": source_matches,
        "session_outcome": report["session_outcome"] if valid else None,
        "all_phase_count_conditions_observed": (
            report["all_phase_count_conditions_observed"] if valid else False
        ),
        "failure_counters_unchanged": (
            report["failure_counters_unchanged"] if valid else False
        ),
        "all_software_conditions_observed": (
            report["all_software_conditions_observed"] if valid else False
        ),
        "all_operator_sound_observations_observed": (
            report["all_operator_sound_observations_observed"]
            if valid else False
        ),
        "route_start_failure_counter_delta": (
            report["route_start_failure_counter_delta"] if valid else None
        ),
        "output_switch_failure_counter_delta": (
            report["output_switch_failure_counter_delta"] if valid else None
        ),
        "read_only_review": True,
        "persisted": False,
        "report_authenticated": False,
        "image_identity_authenticated": False,
        "owner_authenticated": False,
        "wifi_owner_security": "unverified",
        "legal_redistribution_approved": False,
        "model_c_license_effective": False,
        "review_required": True,
        "audible_playback_verified": False,
        "dual_a2dp_verified": False,
        "hardware_accepted": False,
        "release_ready": False,
    }


def review_bluetooth_observation(report, *, expected_source_sha=None):
    """Validate canonical structure and arithmetic, never hardware truth."""
    if (expected_source_sha is not None
            and not _valid_source_sha(expected_source_sha)):
        raise ValueError("Invalid expected source SHA")
    try:
        if type(report) is not dict:
            raise ValueError("Invalid Bluetooth observation report")
        outcome = report.get("session_outcome")
        if outcome not in ("completed", "stopped"):
            raise ValueError("Invalid Bluetooth observation report")
        rebuilt = build_bluetooth_observation(
            report["phases"],
            stopped_early=outcome == "stopped",
            image_identity=report["image_identity"],
        )
        if not _strict_json_equal(report, rebuilt):
            raise ValueError("Invalid Bluetooth observation report")
    except (KeyError, TypeError, ValueError, RecursionError):
        raise ValueError("Invalid Bluetooth observation report") from None
    return _bluetooth_review_summary(
        rebuilt, expected_source_sha=expected_source_sha
    )


def review_bluetooth_main(path, *, expected_source_sha=None, output=print):
    try:
        if (expected_source_sha is not None
                and not _valid_source_sha(expected_source_sha)):
            raise ValueError("Invalid expected source SHA")
        result = review_bluetooth_observation(
            load_bluetooth_observation(path),
            expected_source_sha=expected_source_sha,
        )
        code = 0 if result["source_matches_expected"] is not False else 2
    except (OSError, TypeError, ValueError, UnicodeError, RecursionError):
        safe_expected = (
            expected_source_sha if _valid_source_sha(expected_source_sha)
            else None
        )
        result = _bluetooth_review_summary(
            expected_source_sha=safe_expected
        )
        code = 2
    output(json.dumps(result, sort_keys=True, separators=(",", ":")))
    # Exit 0 means only canonical, internally consistent offline input and,
    # when requested, an exact source-SHA match. It is never hardware proof.
    return code


def _consistent_read_only_preflight(report):
    """Only a complete, internally consistent topology summary can prompt.

    A caller-provided ready flag alone is never evidence of USB or PipeWire
    readiness. Even a valid summary is NOT evidence of audible hardware.
    """
    if type(report) is not dict or type(report.get("schema_version")) is not int:
        return False
    checks = report.get("checks")
    if type(checks) is not dict:
        return False
    sinks = checks.get("virtual_sink_unique")
    gates = report.get("hardware_gates")
    if type(sinks) is not dict or type(gates) is not dict:
        return False
    return (
        report["schema_version"] == 1
        and report.get("assessment") == "topology_only_not_hardware_acceptance"
        and report.get("topology_preflight") == "ready_for_manual_test"
        and report.get("release_ready") is False
        and checks.get("pipewire_inspection_succeeded") is True
        and checks.get("edifier_usb_sink_unique") is True
        and set(sinks) == {"music", "laptop", "tablet"}
        and all(sinks[channel] is True for channel in ("music", "laptop", "tablet"))
        and all(gates.get(gate) == "unverified" for gate in (
            "speaker_audible", "three_simultaneous_sources",
            "per_channel_isolation", "mix_clipping",
            "wifi_owner_security", "endurance_24h",
        ))
    )


def observe(preflight, *, ask=input):
    """No automatic audio assertion is possible from PipeWire metadata."""
    ready = _consistent_read_only_preflight(preflight)
    observations = {
        gate: _answer(ask, question) if ready else "not_tested"
        for gate, question in GATES
    }
    return {
        "schema": SCHEMA,
        "classification": "UNVERIFIED_ALPHA_OPERATOR_OBSERVATION_ONLY",
        "preflight": "ready_for_manual_test" if ready else "incomplete",
        "operator_observations": observations,
        "all_questions_answered_observed": all(
            value == "observed" for value in observations.values()
        ) if ready else False,
        "hardware_accepted": False,
        "ownership_authenticated": False,
        "wifi_owner_security": "unverified",
        "legal_redistribution_approved": False,
        "model_c_license_effective": False,
        "release_ready": False,
        "persisted": False,
    }


def main(*, check=probe, ask=input, output=print):
    try:
        topology = check()
    except (OSError, ValueError, TypeError):
        topology = {}
    result = observe(topology, ask=ask)
    output(json.dumps(result, sort_keys=True, separators=(",", ":")))
    # Code 0 means an operator report was produced, NOT hardware acceptance.
    # A nonzero code indicates the PipeWire prerequisites were not present.
    return 0 if result["preflight"] == "ready_for_manual_test" else 2


def cli(argv=None, *, check=probe, read_status=_read_local_runtime_status,
        read_identity=_read_local_image_identity, ask=input, output=print):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return main(check=check, ask=ask, output=output)
    if args == ["--bluetooth-reconnect"]:
        return bluetooth_main(
            read_status=read_status, read_identity=read_identity,
            ask=ask, output=output,
        )
    if len(args) == 2 and args[0] == "--review-bluetooth-report":
        return review_bluetooth_main(args[1], output=output)
    if (len(args) == 4 and args[0] == "--review-bluetooth-report"
            and args[2] == "--expected-source-sha"):
        return review_bluetooth_main(
            args[1], expected_source_sha=args[3], output=output
        )
    output(
        "Usage: python3 -m audiohub.manual_acceptance "
        "[--bluetooth-reconnect | --review-bluetooth-report ABSOLUTE_PATH "
        "[--expected-source-sha SHA40]]"
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(cli())
