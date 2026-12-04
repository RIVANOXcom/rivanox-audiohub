"""Offline operator observations are not release or legal approval."""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from audiohub import manual_acceptance as manual

READY = {
    "schema_version": 1,
    "assessment": "topology_only_not_hardware_acceptance",
    "topology_preflight": "ready_for_manual_test",
    "release_ready": False,
    "checks": {
        "pipewire_inspection_succeeded": True,
        "edifier_usb_sink_unique": True,
        "virtual_sink_unique": {"music": True, "laptop": True, "tablet": True},
        "bluetooth_source_count": 1,
    },
    "hardware_gates": {
        "speaker_audible": "unverified",
        "three_simultaneous_sources": "unverified",
        "per_channel_isolation": "unverified",
        "mix_clipping": "unverified",
        "wifi_owner_security": "unverified",
        "endurance_24h": "unverified",
    },
}
INCOMPLETE = {"topology_preflight": "incomplete", "release_ready": False}
IMAGE_IDENTITY = {
    "status": "embedded_unverified_alpha",
    "source_sha": "a" * 40,
    "pi_gen_sha": "b" * 40,
    "ci_run_id": 47201194418,
}


class OfflineHardwareAcceptanceTests(unittest.TestCase):
    @staticmethod
    def bluetooth_snapshot(sources, routes, **updates):
        value = {
            "runtime_status": "recent",
            "usb_audio_route_ready": True,
            "source_route_policy_valid": True,
            "virtual_audio_channels": 3,
            "bluetooth_audio_sources": sources,
            "active_audio_routes": routes,
            "route_start_failures": 1,
            "output_switch_failures": 0,
        }
        value.update(updates)
        return value

    def completed_bluetooth_report(self, *, image_identity=IMAGE_IDENTITY,
                                   route_failures=None,
                                   output_failures=None):
        route_failures = route_failures or (1, 1, 1, 1)
        output_failures = output_failures or (0, 0, 0, 0)
        phases = {}
        for index, (name, _, _) in enumerate(manual.BLUETOOTH_PHASES):
            sources, routes = manual._BLUETOOTH_EXPECTED_COUNTS[name]
            phases[name] = manual._bluetooth_phase_result(
                name,
                self.bluetooth_snapshot(
                    sources,
                    routes,
                    route_start_failures=route_failures[index],
                    output_switch_failures=output_failures[index],
                ),
                "observed",
            )
        return manual.build_bluetooth_observation(
            phases, image_identity=image_identity
        )

    def test_all_real_operator_yes_answers_are_still_unverified(self):
        asked = []
        result = manual.observe(READY, ask=lambda prompt: (asked.append(prompt), "yes")[1])
        self.assertEqual(len(asked), len(manual.GATES))
        self.assertTrue(result["all_questions_answered_observed"])
        self.assertFalse(result["hardware_accepted"])
        self.assertFalse(result["ownership_authenticated"])
        self.assertFalse(result["legal_redistribution_approved"])
        self.assertFalse(result["model_c_license_effective"])
        self.assertFalse(result["release_ready"])
        self.assertFalse(result["persisted"])

    def test_failures_are_retained_only_as_fixed_categories(self):
        result = manual.observe(READY, ask=lambda prompt: "no")
        self.assertEqual(set(result["operator_observations"].values()), {"failed"})
        self.assertFalse(result["all_questions_answered_observed"])

    def test_skip_never_implies_observation(self):
        result = manual.observe(READY, ask=lambda prompt: "")
        self.assertEqual(set(result["operator_observations"].values()), {"not_tested"})
        self.assertFalse(result["all_questions_answered_observed"])

    def test_observer_free_text_cannot_leak_password_or_mac(self):
        text = "OWNER-PASSWORD / AA:BB:CC:DD:EE:FF"
        result = manual.observe(READY, ask=lambda prompt: text)
        rendered = json.dumps(result)
        self.assertNotIn("OWNER-PASSWORD", rendered)
        self.assertNotIn("AA:BB", rendered)
        self.assertEqual(set(result["operator_observations"].values()), {"not_tested"})

    def test_invalid_answers_are_bounded_to_three_attempts(self):
        called = 0

        def invalid(prompt):
            nonlocal called
            called += 1
            return "maybe"

        result = manual.observe(READY, ask=invalid)
        self.assertEqual(called, len(manual.GATES) * manual.MAX_INPUT_ATTEMPTS)
        self.assertFalse(result["all_questions_answered_observed"])

    def test_invalid_then_valid_is_accepted_without_echoing_raw_input(self):
        choices = iter(["MAC:AA:BB", "  YES  "] * len(manual.GATES))
        result = manual.observe(READY, ask=lambda prompt: next(choices))
        self.assertTrue(result["all_questions_answered_observed"])
        self.assertNotIn("MAC:", json.dumps(result))

    def test_eof_aborts_each_question_as_not_tested(self):
        def closed(prompt):
            raise EOFError()

        result = manual.observe(READY, ask=closed)
        self.assertEqual(set(result["operator_observations"].values()), {"not_tested"})

    def test_keyboard_interrupt_cannot_mark_manual_success(self):
        def interrupted(prompt):
            raise KeyboardInterrupt()

        result = manual.observe(READY, ask=interrupted)
        self.assertFalse(result["all_questions_answered_observed"])

    def test_unexpected_answer_type_is_not_interpreted_as_yes(self):
        result = manual.observe(READY, ask=lambda prompt: True)
        self.assertFalse(result["all_questions_answered_observed"])

    def test_unavailable_topology_never_prompts_for_fake_sound(self):
        question = mock.Mock(side_effect=AssertionError("asked operator"))
        result = manual.observe(INCOMPLETE, ask=question)
        question.assert_not_called()
        self.assertEqual(result["preflight"], "incomplete")
        self.assertFalse(result["all_questions_answered_observed"])

    def test_malformed_preflight_never_prompts(self):
        question = mock.Mock(side_effect=AssertionError("asked operator"))
        for preflight in (None, [], {}, "ready", {"topology_preflight": "ready_for_manual_test",
                                                  "release_ready": True}):
            with self.subTest(value=repr(preflight)):
                self.assertEqual(manual.observe(preflight, ask=question)["preflight"],
                                 "incomplete")
        question.assert_not_called()


    def test_bare_ready_flag_without_real_prerequisites_never_prompts(self):
        question = mock.Mock(side_effect=AssertionError("prompted without proof"))
        result = manual.observe({
            "topology_preflight": "ready_for_manual_test",
            "release_ready": False,
        }, ask=question)
        question.assert_not_called()
        self.assertEqual(result["preflight"], "incomplete")
        self.assertFalse(result["all_questions_answered_observed"])

    def test_contradictory_topology_checks_never_prompt(self):
        question = mock.Mock(side_effect=AssertionError("prompted despite contradiction"))
        for key, field, value in (
            ("checks", "pipewire_inspection_succeeded", False),
            ("checks", "edifier_usb_sink_unique", False),
            ("checks", "virtual_sink_unique", {"music": True, "laptop": False,
                                                "tablet": True}),
            ("checks", "virtual_sink_unique", {"music": True, "laptop": True,
                                                "tablet": True, "extra": True}),
        ):
            import copy
            report = copy.deepcopy(READY)
            report[key][field] = value
            with self.subTest(field=field, value=repr(value)):
                self.assertEqual(
                    manual.observe(report, ask=question)["preflight"], "incomplete"
                )
        question.assert_not_called()

    def test_invalid_preflight_schema_and_claimed_hardware_success_fail_closed(self):
        question = mock.Mock(side_effect=AssertionError("prompted despite bad schema"))
        for edit in (
            {"schema_version": True},
            {"schema_version": 2},
            {"assessment": "hardware_accepted"},
            {"hardware_gates": {"speaker_audible": "observed"}},
            {"release_ready": True},
            {"checks": []},
        ):
            import copy
            report = copy.deepcopy(READY)
            report.update(edit)
            with self.subTest(edit=repr(edit)):
                self.assertEqual(
                    manual.observe(report, ask=question)["preflight"], "incomplete"
                )
        question.assert_not_called()

    def test_consistent_real_preflight_report_allows_prompts_but_never_signoff(self):
        from audiohub import hardware_preflight
        def n(number, name, kind, **other):
            return {"id": number, "type": "PipeWire:Interface:Node",
                    "info": {"props": {"node.name": name,
                                       "media.class": kind, **other}}}
        topology = [
            n(1, "alsa_output.usb-Edifier_R600USB", "Audio/Sink"),
            n(2, "audiohub.music", "Audio/Sink"),
            n(3, "audiohub.laptop", "Audio/Sink"),
            n(4, "audiohub.tablet", "Audio/Sink"),
        ]
        report = hardware_preflight.inspect_topology(topology)
        self.assertEqual(report["topology_preflight"], "ready_for_manual_test")
        answers = manual.observe(report, ask=lambda _: "yes")
        self.assertTrue(answers["all_questions_answered_observed"])
        self.assertFalse(answers["hardware_accepted"])
        self.assertFalse(answers["release_ready"])

    def test_all_observation_fields_have_fixed_nonidentifying_names(self):
        result = manual.observe(READY, ask=lambda prompt: "skip")
        self.assertEqual(set(result["operator_observations"]),
                         {gate for gate, _ in manual.GATES})
        self.assertNotIn("edifier", json.dumps(result).lower())

    def test_main_success_means_report_only_not_product_signoff(self):
        emitted = []
        code = manual.main(check=lambda: READY, ask=lambda prompt: "y",
                           output=emitted.append)
        self.assertEqual(code, 0)
        result = json.loads(emitted[0])
        self.assertTrue(result["all_questions_answered_observed"])
        self.assertFalse(result["hardware_accepted"])
        self.assertFalse(result["release_ready"])

    def test_main_incomplete_returns_code_two_and_private_json(self):
        emitted = []
        code = manual.main(check=lambda: INCOMPLETE, output=emitted.append)
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(emitted[0])["preflight"], "incomplete")

    def test_failed_probe_cannot_force_hardware_success(self):
        emitted = []

        def fail():
            raise OSError("device serial OWNER-SECRET")

        code = manual.main(check=fail, output=emitted.append)
        self.assertEqual(code, 2)
        self.assertNotIn("OWNER-SECRET", emitted[0])
        self.assertFalse(json.loads(emitted[0])["release_ready"])

    def test_review_gates_are_false_for_every_possible_manual_answer(self):
        for choice in ("yes", "no", "skip"):
            report = manual.observe(READY, ask=lambda prompt: choice)
            self.assertFalse(report["ownership_authenticated"])
            self.assertFalse(report["legal_redistribution_approved"])
            self.assertFalse(report["model_c_license_effective"])
            self.assertFalse(report["release_ready"])
            self.assertEqual(report["wifi_owner_security"], "unverified")

    def test_cli_module_does_not_write_or_open_network_sockets(self):
        source = (Path(__file__).resolve().parents[1] /
                  "src/audiohub/manual_acceptance.py").read_text()
        self.assertNotIn("import socket", source)
        self.assertNotIn("write_text(", source)
        self.assertNotIn("write_bytes(", source)
        self.assertNotIn("os.O_WRONLY", source)
        self.assertNotIn("os.O_RDWR", source)
        self.assertNotIn("os.O_CREAT", source)
        self.assertNotIn("subprocess.", source)

    def test_bluetooth_reconnect_sequence_is_observed_but_never_certified(self):
        snapshots = iter((
            self.bluetooth_snapshot(1, 1, route_start_failures=2),
            self.bluetooth_snapshot(0, 0, route_start_failures=2),
            self.bluetooth_snapshot(1, 1, route_start_failures=2),
            self.bluetooth_snapshot(2, 2, route_start_failures=2),
        ))
        answers = iter(("capture", "yes") * len(manual.BLUETOOTH_PHASES))
        result = manual.observe_bluetooth(
            read_status=lambda: next(snapshots), ask=lambda _: next(answers)
        )
        self.assertTrue(result["all_phase_count_conditions_observed"])
        self.assertTrue(result["failure_counters_unchanged"])
        self.assertTrue(result["all_software_conditions_observed"])
        self.assertTrue(result["all_operator_sound_observations_observed"])
        self.assertEqual(result["route_start_failure_counter_delta"], 0)
        self.assertEqual(result["output_switch_failure_counter_delta"], 0)
        self.assertFalse(result["audible_playback_verified"])
        self.assertFalse(result["dual_a2dp_verified"])
        self.assertFalse(result["hardware_accepted"])
        self.assertFalse(result["owner_authenticated"])
        self.assertEqual(result["wifi_owner_security"], "unverified")
        self.assertFalse(result["legal_redistribution_approved"])
        self.assertFalse(result["model_c_license_effective"])
        self.assertFalse(result["release_ready"])
        self.assertFalse(result["persisted"])
        self.assertTrue(result["read_only"])
        self.assertEqual(result["image_identity"], {"status": "unavailable"})

    def test_bluetooth_report_binds_only_fixed_unverified_image_identity(self):
        report = self.completed_bluetooth_report()
        self.assertEqual(report["schema"], manual.BLUETOOTH_SCHEMA)
        self.assertEqual(report["image_identity"], IMAGE_IDENTITY)
        self.assertFalse(report["hardware_accepted"])
        unsafe = dict(IMAGE_IDENTITY, owner="PRIVATE OWNER")
        sanitized = self.completed_bluetooth_report(image_identity=unsafe)
        self.assertEqual(sanitized["image_identity"], {"status": "unavailable"})
        self.assertNotIn("PRIVATE OWNER", json.dumps(sanitized))

    def test_bluetooth_observer_reads_image_identity_once_and_fails_closed(self):
        snapshots = iter((
            self.bluetooth_snapshot(1, 1), self.bluetooth_snapshot(0, 0),
            self.bluetooth_snapshot(1, 1), self.bluetooth_snapshot(2, 2),
        ))
        answers = iter(("capture", "yes") * len(manual.BLUETOOTH_PHASES))
        identity = mock.Mock(return_value=IMAGE_IDENTITY)
        report = manual.observe_bluetooth(
            read_status=lambda: next(snapshots), read_identity=identity,
            ask=lambda _: next(answers),
        )
        identity.assert_called_once_with()
        self.assertEqual(report["image_identity"], IMAGE_IDENTITY)

        def private_failure():
            raise OSError("PRIVATE IMAGE PATH")

        skipped = manual.observe_bluetooth(
            read_status=mock.Mock(side_effect=AssertionError("read skipped")),
            read_identity=private_failure,
            ask=lambda _: "skip",
        )
        self.assertEqual(skipped["image_identity"], {"status": "unavailable"})
        self.assertNotIn("PRIVATE IMAGE PATH", json.dumps(skipped))

    def test_bluetooth_new_failure_prevents_positive_software_summary(self):
        phases = {}
        for index, (name, _, _) in enumerate(manual.BLUETOOTH_PHASES):
            sources, routes = manual._BLUETOOTH_EXPECTED_COUNTS[name]
            phases[name] = manual._bluetooth_phase_result(
                name,
                self.bluetooth_snapshot(
                    sources, routes, route_start_failures=2 + (index == 3)
                ),
                "observed",
            )
        result = manual.build_bluetooth_observation(phases)
        self.assertTrue(result["all_phase_count_conditions_observed"])
        self.assertFalse(result["failure_counters_unchanged"])
        self.assertFalse(result["all_software_conditions_observed"])
        self.assertEqual(result["route_start_failure_counter_delta"], 1)
        self.assertEqual(result["output_switch_failure_counter_delta"], 0)
        self.assertFalse(result["hardware_accepted"])

    def test_bluetooth_disconnect_and_dual_counts_must_match_exactly(self):
        phases = {}
        for name, sources, routes in (
            ("primary_connected", 1, 1),
            ("primary_disconnected", 1, 0),
            ("primary_reconnected", 1, 1),
            ("dual_connected", 2, 1),
        ):
            phases[name] = manual._bluetooth_phase_result(
                name, self.bluetooth_snapshot(sources, routes), "observed"
            )
        result = manual.build_bluetooth_observation(phases)
        self.assertFalse(result["all_software_conditions_observed"])
        self.assertFalse(phases["primary_disconnected"]["software_condition_observed"])
        self.assertFalse(phases["dual_connected"]["software_condition_observed"])
        self.assertFalse(result["dual_a2dp_verified"])

    def test_bluetooth_stale_or_malformed_status_fails_closed_without_identifiers(self):
        bad = self.bluetooth_snapshot(1, 1)
        bad.update({
            "bluetooth_audio_sources": True,
            "address": "AA:BB:CC:DD:EE:FF",
            "owner": "PRIVATE-OWNER",
        })
        records = iter((bad, None, {"runtime_status": "stale"}, {"secret": "TOKEN"}))
        answers = iter(("capture", "yes") * len(manual.BLUETOOTH_PHASES))
        report = manual.observe_bluetooth(
            read_status=lambda: next(records), ask=lambda _: next(answers)
        )
        rendered = json.dumps(report)
        self.assertFalse(report["all_software_conditions_observed"])
        self.assertNotIn("AA:BB", rendered)
        self.assertNotIn("PRIVATE-OWNER", rendered)
        self.assertNotIn("TOKEN", rendered)
        for phase in report["phases"].values():
            self.assertEqual(phase["runtime"]["runtime_status"],
                             "unavailable_or_stale")

    def test_bluetooth_skip_and_stop_never_read_or_claim_results(self):
        reader = mock.Mock(side_effect=AssertionError("read skipped phase"))
        answers = iter(("skip", "stop"))
        report = manual.observe_bluetooth(
            read_status=reader, ask=lambda _: next(answers)
        )
        reader.assert_not_called()
        self.assertEqual(report["session_outcome"], "stopped")
        self.assertFalse(report["all_software_conditions_observed"])
        self.assertFalse(report["all_operator_sound_observations_observed"])
        self.assertIsNone(report["route_start_failure_counter_delta"])
        for phase in report["phases"].values():
            self.assertEqual(phase["capture"], "not_tested")
            self.assertEqual(phase["operator_sound_observation"], "not_tested")

    def test_bluetooth_free_text_is_discarded_after_bounded_attempts(self):
        calls = 0

        def unsafe(_prompt):
            nonlocal calls
            calls += 1
            return "OWNER-PASSWORD AA:BB:CC:DD:EE:FF"

        reader = mock.Mock(side_effect=AssertionError("invalid action captured"))
        report = manual.observe_bluetooth(read_status=reader, ask=unsafe)
        self.assertEqual(calls, len(manual.BLUETOOTH_PHASES) * manual.MAX_INPUT_ATTEMPTS)
        reader.assert_not_called()
        rendered = json.dumps(report)
        self.assertNotIn("OWNER-PASSWORD", rendered)
        self.assertNotIn("AA:BB", rendered)

    def test_bluetooth_counter_reset_is_unknown_not_negative(self):
        phases = {}
        for index, (name, _, _) in enumerate(manual.BLUETOOTH_PHASES):
            sources, routes = manual._BLUETOOTH_EXPECTED_COUNTS[name]
            failures = 7 if index == 0 else 1
            phases[name] = manual._bluetooth_phase_result(
                name,
                self.bluetooth_snapshot(
                    sources, routes, route_start_failures=failures
                ),
                "observed",
            )
        result = manual.build_bluetooth_observation(phases)
        self.assertIsNone(result["route_start_failure_counter_delta"])
        self.assertFalse(result["failure_counters_unchanged"])
        self.assertFalse(result["all_software_conditions_observed"])

    def test_bluetooth_transient_failure_spike_cannot_look_unchanged(self):
        result = self.completed_bluetooth_report(
            route_failures=(2, 3, 2, 2)
        )
        self.assertIsNone(result["route_start_failure_counter_delta"])
        self.assertFalse(result["failure_counters_unchanged"])
        self.assertFalse(result["all_software_conditions_observed"])

    def test_bluetooth_untested_sound_and_false_stop_are_rejected(self):
        with self.assertRaises(ValueError):
            manual._bluetooth_phase_result(
                "primary_connected", sound="observed", skipped=True
            )
        report = self.completed_bluetooth_report()
        with self.assertRaises(ValueError):
            manual.build_bluetooth_observation(
                report["phases"], stopped_early=True,
                image_identity=IMAGE_IDENTITY,
            )
        with self.assertRaises(ValueError):
            manual.build_bluetooth_observation(
                report["phases"], stopped_early=1,
                image_identity=IMAGE_IDENTITY,
            )

    def test_bluetooth_offline_review_rebuilds_canonical_report_only(self):
        report = self.completed_bluetooth_report()
        review = manual.review_bluetooth_observation(
            report, expected_source_sha="a" * 40
        )
        self.assertTrue(review["canonical_report_valid"])
        self.assertTrue(review["source_matches_expected"])
        self.assertEqual(review["source_sha"], "a" * 40)
        self.assertEqual(review["ci_run_id"], IMAGE_IDENTITY["ci_run_id"])
        self.assertTrue(review["all_software_conditions_observed"])
        self.assertNotIn("phases", review)
        self.assertFalse(review["report_authenticated"])
        self.assertFalse(review["image_identity_authenticated"])
        self.assertFalse(review["owner_authenticated"])
        self.assertEqual(review["wifi_owner_security"], "unverified")
        self.assertFalse(review["legal_redistribution_approved"])
        self.assertFalse(review["model_c_license_effective"])
        self.assertTrue(review["review_required"])
        self.assertFalse(review["audible_playback_verified"])
        self.assertFalse(review["dual_a2dp_verified"])
        self.assertFalse(review["hardware_accepted"])
        self.assertFalse(review["release_ready"])

    def test_bluetooth_offline_review_rejects_every_tampered_layer(self):
        report = self.completed_bluetooth_report()
        tampered = []

        value = copy.deepcopy(report)
        value["owner_secret"] = "AA:BB:CC:DD:EE:FF"
        tampered.append(value)
        value = copy.deepcopy(report)
        value["schema"] = "rivanox-audiohub-bluetooth-reconnect-observation/1"
        tampered.append(value)
        value = copy.deepcopy(report)
        value["hardware_accepted"] = True
        tampered.append(value)
        value = copy.deepcopy(report)
        value["hardware_accepted"] = 0
        tampered.append(value)
        value = copy.deepcopy(report)
        value["read_only"] = 1
        tampered.append(value)
        value = copy.deepcopy(report)
        value["all_software_conditions_observed"] = False
        tampered.append(value)
        value = copy.deepcopy(report)
        value["all_software_conditions_observed"] = 1
        tampered.append(value)
        value = copy.deepcopy(report)
        value["route_start_failure_counter_delta"] = 1
        tampered.append(value)
        value = copy.deepcopy(report)
        value["phases"]["primary_connected"]["runtime"]["address"] = (
            "AA:BB:CC:DD:EE:FF"
        )
        tampered.append(value)
        value = copy.deepcopy(report)
        value["phases"]["primary_connected"][
            "expected_bluetooth_sources"
        ] = 2
        tampered.append(value)
        value = copy.deepcopy(report)
        value["phases"]["primary_connected"][
            "expected_bluetooth_sources"
        ] = True
        tampered.append(value)
        value = copy.deepcopy(report)
        value["phases"]["primary_connected"][
            "software_condition_observed"
        ] = 1
        tampered.append(value)
        value = copy.deepcopy(report)
        value["phases"]["primary_connected"]["runtime"][
            "bluetooth_audio_sources"
        ] = True
        tampered.append(value)
        value = copy.deepcopy(report)
        value["image_identity"]["owner"] = "PRIVATE OWNER"
        tampered.append(value)
        value = copy.deepcopy(report)
        value["session_outcome"] = "verified"
        tampered.append(value)
        value = copy.deepcopy(report)
        value["session_outcome"] = "stopped"
        tampered.append(value)
        value = copy.deepcopy(report)
        del value["failure_counters_unchanged"]
        tampered.append(value)

        for candidate in tampered:
            with self.subTest(candidate_keys=sorted(candidate)):
                with self.assertRaisesRegex(
                        ValueError, "Invalid Bluetooth observation report"):
                    manual.review_bluetooth_observation(candidate)

    def test_bluetooth_json_decoder_is_strict_and_bounded(self):
        raw = json.dumps(
            self.completed_bluetooth_report(),
            sort_keys=True, separators=(",", ":"),
        ).encode("ascii")
        self.assertLessEqual(len(raw), manual.MAX_BLUETOOTH_REPORT_BYTES)
        self.assertEqual(manual._decode_bluetooth_observation(raw)["schema"],
                         manual.BLUETOOTH_SCHEMA)
        bad = (
            raw.replace(b'{"all_operator', b'{"schema":"duplicate",'
                        b'"schema":"duplicate-2","all_operator', 1),
            raw.replace(
                b'"runtime_status":"recent"',
                b'"runtime_status":"recent",'
                b'"runtime_status":"unavailable_or_stale"',
                1,
            ),
            b'{"value":NaN}',
            b'{"value":Infinity}',
            b'{"value":1.0}',
            b'{"value":1e999}',
            b'{"value":123456789012345678901}',
            b'{"owner":"\xff"}',
            b'[' * 9 + b'0' + b']' * 9,
            raw + b'{}',
            b'',
            b'x' * (manual.MAX_BLUETOOTH_REPORT_BYTES + 1),
        )
        for document in bad:
            with self.subTest(prefix=document[:20]):
                with self.assertRaisesRegex(
                        ValueError, "Invalid Bluetooth observation report"):
                    manual._decode_bluetooth_observation(document)

    @unittest.skipUnless(os.name == "posix", "secure import is POSIX-only")
    def test_bluetooth_file_import_refuses_links_permissions_and_relative_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            report = self.completed_bluetooth_report()
            raw = json.dumps(report, sort_keys=True, separators=(",", ":"))
            path = folder / "report.json"
            path.write_text(raw, encoding="ascii")
            path.chmod(0o600)
            before = path.stat()
            self.assertEqual(manual.load_bluetooth_observation(path), report)
            after = path.stat()
            self.assertEqual(before.st_size, after.st_size)
            self.assertEqual(before.st_mtime_ns, after.st_mtime_ns)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(Path("report.json"))
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation("//tmp/report.json")

            linked = folder / "linked.json"
            linked.symlink_to(path)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(linked)
            linked.unlink()

            hardlinked = folder / "hardlinked.json"
            os.link(path, hardlinked)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(path)
            hardlinked.unlink()

            path.chmod(0o620)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(path)
            path.chmod(0o600)

            actual = folder / "actual"
            actual.mkdir()
            nested = actual / "report.json"
            nested.write_text(raw, encoding="ascii")
            nested.chmod(0o600)
            alias = folder / "alias"
            alias.symlink_to(actual, target_is_directory=True)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(alias / "report.json")

            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(folder)
            fifo = folder / "report.fifo"
            os.mkfifo(fifo, 0o600)
            with self.assertRaises(ValueError):
                manual.load_bluetooth_observation(fifo)

    @unittest.skipUnless(os.name == "posix", "secure import is POSIX-only")
    def test_bluetooth_review_cli_is_offline_bounded_and_source_aware(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.json"
            path.write_text(
                json.dumps(self.completed_bluetooth_report(),
                           sort_keys=True, separators=(",", ":")),
                encoding="ascii",
            )
            path.chmod(0o600)
            emitted = []
            forbidden = mock.Mock(side_effect=AssertionError("hardware read"))
            code = manual.cli(
                ["--review-bluetooth-report", str(path),
                 "--expected-source-sha", "a" * 40],
                check=forbidden, read_status=forbidden,
                read_identity=forbidden, ask=forbidden, output=emitted.append,
            )
            self.assertEqual(code, 0)
            forbidden.assert_not_called()
            review = json.loads(emitted[-1])
            self.assertTrue(review["canonical_report_valid"])
            self.assertTrue(review["source_matches_expected"])

            emitted.clear()
            code = manual.cli(
                ["--review-bluetooth-report", str(path),
                 "--expected-source-sha", "c" * 40],
                output=emitted.append,
            )
            self.assertEqual(code, 2)
            review = json.loads(emitted[-1])
            self.assertTrue(review["canonical_report_valid"])
            self.assertFalse(review["source_matches_expected"])
            self.assertFalse(review["hardware_accepted"])

            path.write_text('{"secret":"OWNER-PASSWORD"}', encoding="ascii")
            path.chmod(0o600)
            emitted.clear()
            self.assertEqual(manual.review_bluetooth_main(
                path, output=emitted.append), 2)
            rendered = emitted[-1]
            self.assertNotIn("OWNER-PASSWORD", rendered)
            self.assertNotIn(str(path), rendered)
            self.assertFalse(json.loads(rendered)["canonical_report_valid"])

            emitted.clear()
            self.assertEqual(manual.review_bluetooth_main(
                path, expected_source_sha="OWNER-PASSWORD",
                output=emitted.append), 2)
            self.assertNotIn("OWNER-PASSWORD", emitted[-1])
            self.assertIsNone(json.loads(emitted[-1])["expected_source_sha"])

    def test_bluetooth_cli_mode_and_unknown_mode_are_bounded(self):
        snapshots = iter((
            self.bluetooth_snapshot(1, 1), self.bluetooth_snapshot(0, 0),
            self.bluetooth_snapshot(1, 1), self.bluetooth_snapshot(2, 2),
        ))
        answers = iter(("capture", "skip") * len(manual.BLUETOOTH_PHASES))
        emitted = []
        code = manual.cli(
            ["--bluetooth-reconnect"], read_status=lambda: next(snapshots),
            read_identity=lambda: None, ask=lambda _: next(answers),
            output=emitted.append,
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(emitted[0])["schema"], manual.BLUETOOTH_SCHEMA)
        self.assertFalse(json.loads(emitted[0])["hardware_accepted"])
        emitted.clear()
        self.assertEqual(manual.cli(["--unknown"], output=emitted.append), 2)
        self.assertEqual(emitted, [
            "Usage: python3 -m audiohub.manual_acceptance "
            "[--bluetooth-reconnect | --review-bluetooth-report ABSOLUTE_PATH "
            "[--expected-source-sha SHA40]]"
        ])


if __name__ == "__main__":
    unittest.main()
