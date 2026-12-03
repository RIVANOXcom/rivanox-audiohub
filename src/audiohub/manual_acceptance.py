# SPDX-License-Identifier: AGPL-3.0-only
"""Interactive OFFLINE hardware observation checklist, not a product signoff.

Run on the Pi's local user console after connecting the real USB Edifier.
It never plays audio, pairs devices, writes files, or opens a network socket.
The operator's free text is NOT retained; output has no identifiers.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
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

BLUETOOTH_SCHEMA = "rivanox-audiohub-bluetooth-reconnect-observation/1"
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
    if len(values) < 2 or values[-1] < values[0]:
        return None
    return values[-1] - values[0]


def build_bluetooth_observation(phases, *, stopped_early=False):
    """Build a privacy-bounded report that can never certify hardware."""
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
                or phase != _bluetooth_phase_result(
                    name,
                    phase["runtime"],
                    phase["operator_sound_observation"],
                    skipped=phase["capture"] == "not_tested",
                )):
            raise ValueError("Invalid Bluetooth observation phase")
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


def observe_bluetooth(*, read_status, ask=input):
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
    return build_bluetooth_observation(phases, stopped_early=stopped)


def _read_local_runtime_status():
    """Read the existing private runtime status on Pi; never query BlueZ."""
    if os.name != "posix" or not hasattr(os, "getuid"):
        return None
    from .firstboot_diag import sample
    user_id = os.getuid()
    path = Path("/run/user") / str(user_id) / "audiohub/runtime-status.json"
    return sample(path, user_id)


def bluetooth_main(*, read_status=_read_local_runtime_status,
                   ask=input, output=print):
    result = observe_bluetooth(read_status=read_status, ask=ask)
    output(json.dumps(result, sort_keys=True, separators=(",", ":")))
    # Exit 0 means the bounded observation report was produced, not that any
    # source, sound, reconnect, hardware or release requirement passed.
    return 0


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
        ask=input, output=print):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return main(check=check, ask=ask, output=output)
    if args == ["--bluetooth-reconnect"]:
        return bluetooth_main(read_status=read_status, ask=ask, output=output)
    output("Usage: python3 -m audiohub.manual_acceptance [--bluetooth-reconnect]")
    return 2


if __name__ == "__main__":
    raise SystemExit(cli())
