#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Isolated synthetic logic tests, NOT human/visual verification.
Only temporary synthetic bytes are used. Never approve a real image here.
Run: python3 scripts/test_release_gate.py [--report /existing/parent/result.json]
"""
import argparse
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import release_gate as gate


class SyntheticTerminal(io.StringIO):
    def isatty(self):
        return True


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='synthetic-release-test-')
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.req = {
            'scope': 'ring_worn', 'confirmation_reference': 'SYNTHETIC TEST ONLY',
            'expected_inserted_fingers': 1, 'position_expected': 'TEST_POSITION',
            'required_items': {name: {'requirement': 'SYNTHETIC ' + name}
                               for name in sorted(gate.REQUIRED)},
        }
        self.checks = {'items': {name: {'source': 'host_observation', 'status': 'pass',
                                      'evidence': 'SYNTHETIC TEST EVIDENCE'}
                                 for name in sorted(gate.REQUIRED)}}
        self.sources = {}
        for role in gate.ROLES:
            path = self.root / ('audit-input-test-v1.txt' if role == 'audit' else role + '.txt')
            path.write_text('SYNTHETIC TEST ONLY ' + role, encoding='utf-8')
            self.sources[role] = str(path)
        self.write_inputs()

    def write_inputs(self):
        gate.save(self.sources['requirements'], self.req)
        gate.save(self.sources['checks'], self.checks)

    def packet(self):
        self.write_inputs()
        with redirect_stdout(io.StringIO()):
            gate.prepare(SimpleNamespace(**self.sources, out_dir=str(self.root / 'review')))
        return self.root / 'review/packet.json'

    def release(self, packet, answers):
        # Unit simulation ONLY. No PTY and no actual user or actual image approval.
        with patch.object(gate.sys, 'stdin', SyntheticTerminal()), \
             patch.object(gate.sys, 'stdout', SyntheticTerminal()), \
             patch('builtins.input', side_effect=answers):
            gate.human_release(SimpleNamespace(packet=str(packet), out_dir=str(self.root / 'approved')))

    def answers(self, packet):
        values = ['SYNTHETIC REVIEWER', 'YES', '1', 'TEST PATHS', 'TEST BOUNDARIES',
                  'TEST OUTSIDE', 'TEST_POSITION']
        for _ in self.req['required_items']:
            values += ['PASS', 'SYNTHETIC TEST OBSERVATION']
        return values + ['APPROVE ' + gate.digest(packet)]

    def test_prepare_is_pending_and_check_never_releases(self):
        p = self.packet()
        self.assertEqual(gate.load(p)['state'], 'pending_human_review')
        with redirect_stdout(io.StringIO()) as output:
            code = gate.main(['check', '--packet', str(p)])
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(output.getvalue())['release_allowed'])
        self.assertFalse((self.root / 'approved').exists())

    def test_noninteractive_cannot_release_even_with_forged_flag(self):
        p = self.packet()
        data = gate.load(p)
        data['human_confirmed'] = True
        data['model_pass'] = True
        gate.save(p, data)
        run = subprocess.run([sys.executable, str(Path(gate.__file__)), 'human-release',
                              '--packet', str(p), '--out-dir', str(self.root / 'approved')],
                             input='YES\nAPPROVE\n', capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertFalse((self.root / 'approved').exists())

    def test_missing_position_field_blocks(self):
        del self.req['position_expected']
        with self.assertRaises(gate.Blocked):
            self.packet()

    def test_explicit_null_position_has_no_name_requirement(self):
        self.req['position_expected'] = None
        self.req['required_items']['finger_position']['requirement'] = 'SYNTHETIC NO POSITION REQUIREMENT'
        gate.validate_packet(self.packet(), require_clear=True)

    def test_shared_audit_cannot_be_bound_directly(self):
        path = self.root / 'audit.md'
        path.write_text('SYNTHETIC SHARED SUMMARY')
        self.sources['audit'] = str(path)
        with self.assertRaises(gate.Blocked):
            self.packet()

    def test_shared_summary_append_does_not_invalidate_two_pending_packets(self):
        shared = self.root / 'audit.md'
        shared.write_text('SYNTHETIC SHARED SUMMARY')
        first = self.packet()
        second_audit = self.root / 'audit-input-test2-v1.txt'
        second_audit.write_text('SYNTHETIC SECOND FROZEN AUDIT')
        second_sources = dict(self.sources, audit=str(second_audit))
        with redirect_stdout(io.StringIO()):
            gate.prepare(SimpleNamespace(**second_sources, out_dir=str(self.root / 'review2')))
        shared.write_text('SYNTHETIC SUMMARY PLUS APPROVAL NOTE')
        gate.validate_packet(first, require_clear=True)
        gate.validate_packet(self.root / 'review2/packet.json', require_clear=True)

    def test_cli_prepare_uses_audit_input_flag_and_stays_pending(self):
        command = [sys.executable, str(Path(gate.__file__)), 'prepare']
        for role in gate.ROLES:
            command += ['--audit-input' if role == 'audit' else '--' + role, self.sources[role]]
        command += ['--out-dir', str(self.root / 'cli-review')]
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(json.loads(run.stdout)['release_allowed'])

    def test_model_pass_not_accepted(self):
        self.checks['items']['wearing_attachment']['source'] = 'model'
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(self.packet(), require_clear=True)

    def test_each_bad_status_blocks(self):
        for status in ('reject', 'uncertain', 'not_verified', 'not_applicable', 'approved', None):
            with self.subTest(status=status):
                checks = deepcopy(self.checks)
                checks['items']['wearing_attachment']['status'] = status
                gate.save(self.sources['checks'], checks)
                # Unique packet per subcase.
                path = self.root / ('review-' + str(status))
                with redirect_stdout(io.StringIO()):
                    gate.prepare(SimpleNamespace(**self.sources, out_dir=str(path)))
                with self.assertRaises(gate.Blocked):
                    gate.validate_packet(path / 'packet.json', require_clear=True)

    def test_missing_item_and_evidence_block(self):
        del self.checks['items']['human_anatomy']
        p = self.packet()
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_empty_visible_evidence_blocks(self):
        self.checks['items']['wearing_attachment']['evidence'] = ''
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(self.packet(), require_clear=True)

    def test_required_item_cannot_be_removed(self):
        del self.req['required_items']['composition']
        with self.assertRaises(gate.Blocked):
            self.packet()

    def test_confirmed_position_cannot_be_exempted(self):
        self.req['required_items']['finger_position']['allow_not_applicable'] = True
        with self.assertRaises(gate.Blocked):
            self.packet()

    def test_missing_confirmation_reference_blocks(self):
        self.req['confirmation_reference'] = ''
        with self.assertRaises(gate.Blocked):
            self.packet()

    def test_original_image_changed_old_packet_blocks(self):
        p = self.packet()
        Path(self.sources['image']).write_text('SYNTHETIC NEW VERSION')
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_snapshot_changed_blocks(self):
        p = self.packet()
        (p.parent / gate.load(p)['files']['hand']['snapshot']).write_text('CHANGED TEST')
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_missing_snapshot_blocks(self):
        p = self.packet()
        (p.parent / gate.load(p)['files']['ring']['snapshot']).unlink()
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_changed_requirement_version_blocks(self):
        p = self.packet()
        self.req['position_expected'] = 'CHANGED TEST POSITION'
        gate.save(self.sources['requirements'], self.req)
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_imported_approval_state_blocks(self):
        p = self.packet()
        data = gate.load(p)
        data['state'] = 'approved'
        gate.save(p, data)
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(p, require_clear=True)

    def test_wrong_actual_finger_count_blocks(self):
        p = self.packet()
        with self.assertRaises(gate.Blocked):
            self.release(p, ['SYNTHETIC', 'YES', '2'])
        self.assertFalse((self.root / 'approved').exists())

    def test_wrong_position_blocks(self):
        p = self.packet()
        with self.assertRaises(gate.Blocked):
            self.release(p, ['SYNTHETIC', 'YES', '1', 'PATH', 'BOUNDARY', 'OUTSIDE', 'WRONG'])

    def test_no_independent_review_blocks(self):
        p = self.packet()
        with self.assertRaises(gate.Blocked):
            self.release(p, ['SYNTHETIC', 'NO'])

    def test_wrong_final_confirmation_blocks(self):
        p = self.packet()
        answers = self.answers(p)
        answers[-1] = 'APPROVE OLD_VERSION'
        with self.assertRaises(gate.Blocked):
            self.release(p, answers)
        self.assertFalse((self.root / 'approved').exists())

    def test_version_changes_during_review_block(self):
        p = self.packet()
        answers = iter(self.answers(p))
        def changed_input(_):
            value = next(answers)
            if value.startswith('APPROVE '):
                Path(self.sources['audit']).write_text('CHANGED DURING TEST')
            return value
        with self.assertRaises(gate.Blocked):
            self.release(p, changed_input)
        self.assertFalse((self.root / 'approved').exists())

    def test_synthetic_success_export_preserves_bytes_not_identity_proof(self):
        p = self.packet()
        self.release(p, self.answers(p))
        receipt = gate.load(self.root / 'approved/human-release.json')
        self.assertFalse(receipt['identity_authenticated'])
        self.assertEqual(receipt['packet_sha256'], gate.digest(p))
        self.assertEqual(receipt['image_sha256'], gate.digest(self.root / 'approved/approved.txt'))
        self.assertEqual(set(receipt['human_items']), gate.REQUIRED)
        self.assertEqual(gate.load(p)['state'], 'pending_human_review')

    def test_no_overwrite_existing_destination(self):
        p = self.packet()
        (self.root / 'approved').mkdir()
        with self.assertRaises(gate.Blocked):
            self.release(p, self.answers(p))

    def test_additional_necessary_check_cannot_be_omitted(self):
        self.req['required_items']['model_identity'] = {'requirement': 'TEST IDENTITY'}
        with self.assertRaises(gate.Blocked):
            gate.validate_packet(self.packet(), require_clear=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report')
    ns = p.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(GateTests)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    print(stream.getvalue())
    summary = {'synthetic_only': True, 'actual_human_approval_tested': False,
               'visual_accuracy_tested': False, 'tests_run': result.testsRun,
               'failures': len(result.failures), 'errors': len(result.errors),
               'passed': result.wasSuccessful(), 'details': stream.getvalue()}
    if ns.report:
        target = Path(ns.report)
        if not target.parent.is_dir():
            p.error('report parent directory must already exist')
        gate.save(target, summary)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())
