#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local routing, package and synthetic image-helper tests; never calls models.
Run: python3 -B scripts/test_multicategory.py [--report /existing/parent/test.json]
These tests do not measure generated-image quality or actual human approval.
"""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import review_policy as policy
import release_gate as ring_gate

ROOT = Path(__file__).resolve().parents[1]


class RoutingTests(unittest.TestCase):
    def test_all_four_categories_and_presentations(self):
        for category in policy.CATEGORIES:
            for presentation in policy.PRESENTATIONS:
                with self.subTest(category=category, presentation=presentation):
                    result = policy.plan(category, presentation,
                                         'earrings' if category == 'accessories' else None)
                    self.assertEqual(result['state'], 'plan_only')
                    self.assertFalse(result['release_allowed'])
                    self.assertFalse(result['needs_ring_evidence'])
                    self.assertIsNone(result['release_gate_script'])
                    self.assertNotIn('inserted_fingers', result['required_checks'])
                    self.assertEqual('human_anatomy' in result['required_checks'],
                                     presentation in ('worn', 'held'))

    def test_every_accessory_subtype_routes_conditionally(self):
        for subtype in policy.ACCESSORIES:
            for presentation in policy.PRESENTATIONS:
                with self.subTest(subtype=subtype, presentation=presentation):
                    attachment = 'not_worn' if subtype == 'ring' and presentation == 'mannequin' else None
                    result = policy.plan('accessories', presentation, subtype,
                                         ring_attachment=attachment)
                    ring = subtype == 'ring' and presentation == 'worn'
                    self.assertEqual(result['needs_ring_evidence'], ring)
                    self.assertEqual(result['release_gate_script'] is not None, ring)
                    self.assertEqual('inserted_fingers' in result['required_checks'], ring)
                    self.assertFalse(result['release_allowed'])

    def test_ring_wearing_always_needs_human_and_evidence(self):
        result = policy.plan('accessories', 'worn', 'ring')
        self.assertEqual(result['review_route'], 'ring_worn_human_gate')
        self.assertTrue(result['requires_human_review'])
        self.assertEqual(result['special_reference'], 'references/human-review.md')
        self.assertIn('outside_neighbor_evidence', result['required_checks'])
        self.assertNotIn('expected_inserted_fingers', result)  # Never invent a count.

    def test_still_ring_and_held_ring_do_not_require_wearing_packet(self):
        for mode in ('product', 'flat_lay', 'held'):
            result = policy.plan('accessories', mode, 'ring')
            self.assertFalse(result['needs_ring_evidence'])
            self.assertIsNone(result['special_reference'])

    def test_mannequin_ring_unknown_attachment_blocks(self):
        with self.assertRaisesRegex(ValueError, 'requires confirmed'):
            policy.plan('accessories', 'mannequin', 'ring')

    def test_mannequin_actual_wearing_is_independent_of_human_presence(self):
        for attachment in ('worn', 'not_worn'):
            result = policy.plan('accessories', 'mannequin', 'ring',
                                 ring_attachment=attachment)
            self.assertFalse(result['has_person'])
            self.assertFalse(result['release_allowed'])
            self.assertEqual(result['needs_ring_evidence'], attachment == 'worn')
            self.assertIn('mannequin_structure_and_support', result['required_checks'])
            if attachment == 'worn':
                self.assertEqual(result['wearing_subject'], 'mannequin_hand')
                self.assertEqual(result['review_route'], 'ring_worn_human_gate')
                self.assertIn('human_anatomy', result['required_checks'])
                self.assertIsNotNone(result['release_gate_script'])
            else:
                self.assertIsNone(result['wearing_subject'])
                self.assertNotIn('inserted_fingers', result['required_checks'])
                self.assertIsNone(result['release_gate_script'])

    def test_conflicting_or_invalid_ring_attachment_blocks(self):
        for mode, attachment in (('worn', 'not_worn'), ('product', 'worn'),
                                 ('flat_lay', 'worn'), ('held', 'worn'),
                                 ('mannequin', 'unknown'), ('mannequin', False)):
            with self.subTest(mode=mode, attachment=attachment):
                with self.assertRaises(ValueError):
                    policy.plan('accessories', mode, 'ring', ring_attachment=attachment)

    def test_other_products_do_not_accept_ring_attachment_field(self):
        for category, subtype in (('accessories', 'earrings'), ('apparel', None),
                                  ('footwear', None), ('bags', None)):
            with self.assertRaises(ValueError):
                policy.plan(category, 'mannequin', subtype, ring_attachment='not_worn')

    def test_mannequin_cli_requires_confirmation_and_never_approves(self):
        args = [sys.executable, '-B', str(ROOT / 'scripts/review_policy.py'),
                '--category', 'accessories', '--subtype', 'ring',
                '--presentation', 'mannequin']
        unknown = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(unknown.returncode, 2)
        self.assertFalse(unknown.stdout.strip())
        worn = subprocess.run(args + ['--ring-attachment', 'worn'],
                              capture_output=True, text=True)
        self.assertEqual(worn.returncode, 0, worn.stderr)
        result = json.loads(worn.stdout)
        self.assertTrue(result['needs_ring_evidence'])
        self.assertFalse(result['release_allowed'])

    def test_mannequin_requirements_keep_legacy_hand_check_nonexempt(self):
        req = {'scope': 'ring_worn', 'confirmation_reference': 'SYNTHETIC ONLY',
               'expected_inserted_fingers': 1, 'position_expected': None,
               'required_items': {x: {'requirement': 'SYNTHETIC'} for x in ring_gate.REQUIRED}}
        req['required_items']['human_anatomy']['requirement'] = 'SYNTHETIC mannequin hand structure'
        specs = ring_gate.validate_inputs(req, {'items': {}})
        self.assertIn('human_anatomy', specs)  # Schema compatibility, not image review or approval.
        req['required_items']['human_anatomy']['allow_not_applicable'] = True
        with self.assertRaises(ring_gate.Blocked):
            ring_gate.validate_inputs(req, {'items': {}})

    def test_generic_human_request_does_not_use_ring_schema(self):
        for category in ('apparel', 'footwear', 'bags'):
            result = policy.plan(category, 'worn', human_review=True)
            self.assertEqual(result['review_route'], 'category_human_review')
            self.assertTrue(result['requires_human_review'])
            self.assertFalse(result['needs_ring_evidence'])
            self.assertIsNone(result['release_gate_script'])

    def test_background_person_and_specified_model_are_independent(self):
        result = policy.plan('bags', 'product', has_person=True, specified_model=True)
        self.assertIn('human_anatomy', result['required_checks'])
        self.assertIn('specified_model_appearance', result['required_checks'])
        self.assertFalse(result['needs_ring_evidence'])

    def test_specified_model_without_person_blocks(self):
        with self.assertRaises(ValueError):
            policy.plan('apparel', 'flat_lay', specified_model=True)

    def test_accessory_type_cannot_be_guessed(self):
        for subtype in (None, '', 'unknown', '戒指'):
            with self.assertRaises(ValueError):
                policy.plan('accessories', 'worn', subtype)

    def test_unknown_category_or_presentation_blocks(self):
        for category, presentation in (('unknown', 'worn'), ('bags', 'unknown')):
            with self.assertRaises(ValueError):
                policy.plan(category, presentation)

    def test_non_accessories_cannot_inherit_ring_subtype(self):
        with self.assertRaises(ValueError):
            policy.plan('apparel', 'worn', 'ring')

    def test_other_accessory_worn_or_held_requires_custom_human_checks(self):
        for presentation in ('worn', 'held'):
            result = policy.plan('accessories', presentation, 'other')
            self.assertTrue(result['requires_human_review'])
            self.assertIsNone(result['release_gate_script'])

    def test_no_hardcoded_shoe_or_bag_counts(self):
        for category in ('footwear', 'bags'):
            result = policy.plan(category, 'product')
            self.assertEqual(result['quantity_source'], 'confirmed_anchor_and_scene_not_hardcoded')
            self.assertNotIn('expected_count', result)

    def test_open_ended_scan_required_for_all_categories_and_presentations(self):
        for category in policy.CATEGORIES:
            for presentation in policy.PRESENTATIONS:
                result = policy.plan(category, presentation,
                                     'earrings' if category == 'accessories' else None)
                self.assertIn('open_ended_anomalies', result['required_checks'])
                self.assertTrue(result['open_ended_policy']['required'])
                self.assertEqual(result['open_ended_policy']['scope'],
                                 'whole_image_and_relevant_context')
                self.assertFalse(result['release_allowed'])

    def test_unlisted_clear_anomaly_plan_rejects_instead_of_whitelisting(self):
        result = policy.plan('bags', 'product')
        self.assertEqual(result['open_ended_policy']['unlisted_clear_anomaly'], 'reject')
        self.assertFalse(result['release_allowed'])  # Plan, not an observed defect or verdict.

    def test_uncertain_and_unperformed_scan_plan_hold(self):
        result = policy.plan('apparel', 'worn')
        self.assertEqual(result['open_ended_policy']['uncertain_or_missing_evidence'],
                         'hold_for_human_review')
        self.assertEqual(result['open_ended_policy']['scan_not_completed'],
                         'not_verified_do_not_release')
        self.assertIn('not an anomaly detector', result['open_ended_policy']['limitations'])

    def test_open_ended_scan_does_not_replace_ring_gate(self):
        for presentation, attachment in (('worn', None), ('mannequin', 'worn')):
            result = policy.plan('accessories', presentation, 'ring',
                                 ring_attachment=attachment)
            self.assertIn('open_ended_anomalies', result['required_checks'])
            self.assertTrue(result['needs_ring_evidence'])
            self.assertEqual(result['release_gate_script'], 'scripts/release_gate.py')
            self.assertFalse(result['release_allowed'])

    def test_open_ended_plan_is_independent_between_calls(self):
        first = policy.plan('bags', 'product')
        first['required_checks'].remove('open_ended_anomalies')
        first['open_ended_policy']['required'] = False
        second = policy.plan('bags', 'product')
        self.assertIn('open_ended_anomalies', second['required_checks'])
        self.assertTrue(second['open_ended_policy']['required'])
        self.assertIn('open_ended_anomalies', policy.COMMON)

    def test_cli_emits_json_plan_and_blocks_incomplete_type(self):
        script = ROOT / 'scripts/review_policy.py'
        good = subprocess.run([sys.executable, '-B', str(script), '--category', 'apparel',
                               '--presentation', 'flat_lay'], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stderr)
        emitted = json.loads(good.stdout)
        self.assertFalse(emitted['release_allowed'])
        self.assertIn('open_ended_anomalies', emitted['required_checks'])
        self.assertEqual(emitted['open_ended_policy']['unlisted_clear_anomaly'], 'reject')
        bad = subprocess.run([sys.executable, '-B', str(script), '--category', 'accessories',
                              '--presentation', 'worn'], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)

    def test_ring_gate_still_refuses_other_category_scopes(self):
        req = {'scope': 'ring_worn', 'confirmation_reference': 'SYNTHETIC ONLY',
               'expected_inserted_fingers': 1, 'position_expected': None,
               'required_items': {x: {'requirement': 'SYNTHETIC'} for x in ring_gate.REQUIRED}}
        for scope in ('apparel', 'footwear', 'bags', 'accessory', 'generic'):
            other = deepcopy(req)
            other['scope'] = scope
            with self.assertRaises(ring_gate.Blocked):
                ring_gate.validate_inputs(other, {'items': {}})


class PackageTests(unittest.TestCase):
    def test_metadata_structure(self):
        body = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(body.startswith('---\n'))
        header, _ = body[4:].split('\n---\n', 1)
        fields = dict(re.findall(r'^(name|description): ([^\n]+)$', header, re.M))
        self.assertEqual(fields['name'], ROOT.name)
        self.assertRegex(fields['name'], r'^[a-z0-9-]+$')
        self.assertLessEqual(len(fields['description']), 1024)
        self.assertIn('version: "0.2.11"', header)
        self.assertLess(len(body.splitlines()), 500)
        for label in policy.CATEGORIES.values():
            self.assertIn(label, fields['description'])

    def test_cli_dependency_section_is_documented(self):
        """缺 CLI 时 Agent 要能自救：起步检查与官方安装指引必须写在入口文件里。"""
        body = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('## 百炼 CLI 依赖', body)
        self.assertIn('bl --version', body)
        self.assertIn('https://bailian.aliyun.com/cli/install.md', body)
        self.assertRegex(body, r'bailian-cli ≥ \d+\.\d+\.\d+')

    def test_long_references_open_with_a_toc(self):
        """超过百行的参考文件必须有顶部目录，否则按需读取会退化成整文件灌入。"""
        for name in ('prompt-templates.md', 'params-and-costs.md', 'human-review.md'):
            body = (ROOT / 'references' / name).read_text(encoding='utf-8')
            head = '\n'.join(body.splitlines()[:30])
            self.assertIn('## 目录', head, name)

    def test_every_document_link_points_to_a_bundled_file(self):
        for document in ROOT.rglob('*.md'):
            body = document.read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)', body):
                if target.startswith(('http:', 'https:', '#')):
                    continue
                self.assertTrue((document.parent / target.split('#')[0]).is_file(),
                                str(document) + ': ' + target)

    def test_category_sections_and_general_print_preservation(self):
        body = (ROOT / 'references/category-checklists.md').read_text(encoding='utf-8')
        for label in policy.CATEGORIES.values():
            self.assertIn('## ' + label, body)
        template = (ROOT / 'references/prompt-templates.md').read_text(encoding='utf-8')
        self.assertIn('保留目标商品源图自带印花', template)
        self.assertIn('不固定模特或全身', template)
        self.assertIn('不插穿入手指数', template)

    def test_special_rules_match_confirmed_attachment_and_whitespace(self):
        human = (ROOT / 'references/human-review.md').read_text(encoding='utf-8')
        self.assertIn('--ring-attachment worn/not_worn', human)
        self.assertIn('实际假人手', human)
        self.assertIn('用户明确选择后才生效', human)
        self.assertNotIn('海报默认底部至少25%', human)
        main = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('包括套戴在假人手上', main)

    def test_startup_notice_and_two_choices_precede_anchor(self):
        body = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        startup = body.split('### 0.', 1)[1].split('### 1.', 1)[0]
        self.assertIn('第一条用户可见回复必须先告知适用范围', startup)
        self.assertIn('不能先抽锚、上传或调用模型', startup)
        # 四品类必须在主文档的适用范围里声明，并在模板首轮话术里对用户说出。
        scope = body.split('## 适用范围', 1)[1].split('## Prerequisites', 1)[0]
        for category in policy.CATEGORIES.values():
            self.assertIn(category, scope)
        self.assertIn('商品实物图', scope)
        self.assertIn('商品图＋指定模特图', scope)
        # 首轮完整话术只保留一处权威位置：主文档给门槛与指向，话术本体在模板第 0 节。
        # 这样既满足"首轮必须问到"，又避免与模板重复触发 Tier2 HIGH DUPLICATE。
        self.assertIn('prompt-templates.md', startup)
        self.assertIn('本文件不重复', startup)
        self.assertNotIn('1. 素材采用 A', startup)
        template = (ROOT / 'references/prompt-templates.md').read_text(encoding='utf-8')
        section0 = template.split('## 0.', 1)[1].split('## 1.', 1)[0]
        self.assertIn('1. 素材采用 A', section0)
        self.assertIn('2. 四类投放位中需要哪些、各几张', section0)
        self.assertIn('还是修改展示方式', section0)
        self.assertIn('商品实物图', section0)
        self.assertIn('商品图＋指定模特图', section0)

    def test_startup_missing_choices_wait_and_known_choices_do_not_repeat(self):
        body = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        startup = body.split('### 0.', 1)[1].split('### 1.', 1)[0]
        self.assertIn('未明确就等待回答', startup)
        self.assertIn('用户沉默', startup)
        self.assertIn('仅问未答项', startup)
        self.assertIn('两项均已明确时仍先告知并复述选择，不重复询问', startup)
        self.assertIn('不擅自生成替代模特', startup)
        self.assertNotIn('参考已齐则直接进入下一步', startup)

    def test_four_presets_can_be_selected_modified_and_are_not_permission(self):
        template = (ROOT / 'references/prompt-templates.md').read_text(encoding='utf-8')
        presets = template.split('## 2.', 1)[1].split('示意场景', 1)[0]
        for placement in ('主图', '详情图', '社媒种草', '海报底图'):
            self.assertIn('| ' + placement + ' |', presets)
        self.assertIn('每个投放位可单独用预设或修改', presets)
        self.assertIn('比例不等于已确定像素尺寸', presets)
        self.assertIn('预设不强制人物', presets)
        self.assertIn('选择预设不是上传/收费授权', template)
        self.assertIn('不自动四张全做', template)

    def test_open_ended_rule_propagates_to_prompts_records_and_handoff(self):
        main = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        template = (ROOT / 'references/prompt-templates.md').read_text(encoding='utf-8')
        categories = (ROOT / 'references/category-checklists.md').read_text(encoding='utf-8')
        for body in (main, template, categories):
            self.assertIn('检查表不是异常白名单', body)
            self.assertIn('未列明的明确异常', body)
        whole = template.split('## 4.', 1)[1].split('## 5.', 1)[0]
        context = template.split('## 5.', 1)[1].split('## 6.', 1)[0]
        self.assertIn('开放式异常扫描', whole)
        self.assertIn('开放式异常扫描', context)
        self.assertIn('开放式审查记录', main)
        # 交接模板移到 prompt-templates.md 第 8 节，主文档只留指向，避免整段重复。
        self.assertIn('第 8 节', main)
        self.assertNotIn('## 四、', main)
        self.assertTrue('## 8.' in template, '交接模板缺失')
        handoff = template.split('## 8.', 1)[1]
        self.assertIn('首轮告知', handoff)
        self.assertIn('开放式', handoff)
        self.assertIn('范围核对', handoff)
        self.assertIn('必须完成开放式审查', main)

    def test_ring_packet_includes_scan_without_changing_legacy_schema(self):
        human = (ROOT / 'references/human-review.md').read_text(encoding='utf-8')
        self.assertIn('"open_ended_anomalies"', human)
        self.assertIn('不得标not_applicable或设置allow_not_applicable', human)
        req = {'scope': 'ring_worn', 'confirmation_reference': 'SYNTHETIC ONLY',
               'expected_inserted_fingers': 1, 'position_expected': None,
               'required_items': {x: {'requirement': 'SYNTHETIC'} for x in ring_gate.REQUIRED}}
        req['required_items']['open_ended_anomalies'] = {'requirement': 'SYNTHETIC scan'}
        specs = ring_gate.validate_inputs(req, {'items': {}})
        self.assertIn('open_ended_anomalies', specs)  # Schema test only, not actual review.
        self.assertEqual(req['scope'], 'ring_worn')

    def test_no_extra_docs_or_unresolved_todo(self):
        forbidden = {'README.md', 'CHANGELOG.md', 'INSTALLATION_GUIDE.md'}
        for path in ROOT.rglob('*'):
            self.assertNotIn(path.name, forbidden)
            if path.suffix == '.md':
                self.assertNotIn('TO' + 'DO:', path.read_text(encoding='utf-8'))


class EnvironmentGateTests(unittest.TestCase):
    """环境分层契约：像素路径与标准库路径的要求不同，必须可验证，不能静默跳过。"""

    PIXEL_MIN = (3, 11)

    def run_helper(self, name, *args):
        return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / name),
                               *map(str, args)], capture_output=True, text=True)

    def test_guide_only_needs_no_pillow_or_new_python(self):
        result = self.run_helper('compose_crops.py', 'a.png', 'b.png', '--guide-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('第1张=a.png', result.stdout)

    def test_pixel_path_version_gate(self):
        result = self.run_helper('whitespace_gate.py', str(Path(tempfile.gettempdir()) / 'absent.png'))
        if sys.version_info < self.PIXEL_MIN:
            self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
            self.assertIn('3.11', result.stderr)
            self.assertIn('audit.md', result.stderr)
        else:
            self.assertNotIn('需要 Python >= 3.11', result.stderr)


class EvidenceCheckTests(unittest.TestCase):
    """开放式审查与必要项记录的结构校验：证明记录写全了，不证明图是对的。"""

    @staticmethod
    def _good(plan_out):
        items = {name: {'status': 'pass'} for name in plan_out['required_checks']}
        scan = {'status': 'completed', 'method': 'whole image plus relevant context',
                'scope_whole_image': True, 'scope_relevant_context': True,
                'limitations': 'visible range only', 'findings': []}
        provenance = {'category_section': plan_out['category_section'],
                      'checks_run': ['review_policy.py --category %s --presentation %s'
                                     % (plan_out['category'], plan_out['presentation'])]}
        return {'items': items, 'open_ended': scan, 'provenance': provenance}

    def test_complete_record_passes_but_stays_record_only(self):
        plan_out = policy.plan('accessories', 'flat_lay', subtype='hair_accessory')
        verdict = policy.check_evidence(plan_out, self._good(plan_out))
        self.assertEqual(verdict['problems'], [], verdict['problems'])
        self.assertTrue(verdict['release_allowed'])
        self.assertEqual(verdict['state'], 'record_check_only')
        self.assertIn('Not a visual detector', verdict['limitations'])

    def test_missing_or_unfinished_blocks(self):
        plan_out = policy.plan('bags', 'held')
        evidence = self._good(plan_out)
        del evidence['items']['composition']
        evidence['items']['watermark'] = {'status': 'not_applicable_with_reason'}
        evidence['open_ended']['status'] = 'partial'
        joined = ' | '.join(policy.check_evidence(plan_out, evidence)['problems'])
        self.assertIn('missing_or_invalid_record:composition', joined)
        self.assertIn('not_applicable_without_reason:watermark', joined)
        self.assertIn('open_ended_scan_not_completed', joined)

    def test_absent_open_ended_record_blocks(self):
        plan_out = policy.plan('apparel', 'flat_lay')
        evidence = self._good(plan_out)
        del evidence['open_ended']
        joined = ' | '.join(policy.check_evidence(plan_out, evidence)['problems'])
        self.assertIn('open_ended_record_missing', joined)
        self.assertIn('open_ended_scan_not_completed', joined)

    def test_unresolved_finding_blocks(self):
        plan_out = policy.plan('footwear', 'worn')
        evidence = self._good(plan_out)
        evidence['open_ended']['findings'] = [{'location': 'left shoe', 'evidence': 'extra copy',
                                               'violated_requirement': 'confirmed count',
                                               'status': 'rejected', 'review_gap': 'none'}]
        self.assertIn('open_ended_finding_unresolved:0',
                      policy.check_evidence(plan_out, evidence)['problems'])

    def test_required_human_route_needs_record(self):
        plan_out = policy.plan('accessories', 'worn', subtype='ring', ring_attachment='worn')
        self.assertTrue(plan_out['requires_human_review'])
        verdict = policy.check_evidence(plan_out, self._good(plan_out))
        self.assertIn('human_review_required_but_not_recorded', verdict['problems'])
        self.assertFalse(verdict['release_allowed'])

    def test_text_whitelist_is_conditional_not_universal(self):
        """素面发卡、纯色帽子不该被强制逐字核对文字；水印仍恒定（模型可能凭空加字）。"""
        plain = policy.plan('accessories', 'flat_lay', subtype='hair_accessory')
        self.assertNotIn('text_whitelist', plain['required_checks'])
        with_text = policy.plan('accessories', 'flat_lay', subtype='hair_accessory', has_text=True)
        self.assertIn('text_whitelist', with_text['required_checks'])
        for name in ('watermark', 'open_ended_anomalies', 'product_consistency'):
            self.assertIn(name, plain['required_checks'])

    def test_cli_check_evidence_exit_codes(self):
        plan_args = ['--category', 'bags', '--presentation', 'product']
        plan_out = policy.plan('bags', 'product')
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-ev-') as tmp:
            good = Path(tmp) / 'good.json'
            bad = Path(tmp) / 'bad.json'
            good.write_text(json.dumps(self._good(plan_out)), encoding='utf-8')
            broken = self._good(plan_out)
            del broken['items']['composition']
            bad.write_text(json.dumps(broken), encoding='utf-8')
            ok = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'review_policy.py'),
                                 *plan_args, '--check-evidence', str(good)],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            fail = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'review_policy.py'),
                                   *plan_args, '--check-evidence', str(bad)],
                                  capture_output=True, text=True)
            self.assertEqual(fail.returncode, 1)
            self.assertIn('missing_or_invalid_record:composition', fail.stdout)

    def test_check_evidence_is_documented_in_skill(self):
        body = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('--check-evidence', body)
        self.assertIn('record_check_only', body)

    def test_provenance_blocks_unloaded_rules_and_skipped_checks(self):
        """漏读章节与没跑脚本必须变成门禁问题码，而不是靠步骤清单自觉。"""
        plan_out = policy.plan('apparel', 'flat_lay')
        absent = self._good(plan_out)
        del absent['provenance']
        self.assertIn('provenance_missing', policy.check_evidence(plan_out, absent)['problems'])
        wrong = self._good(plan_out)
        wrong['provenance']['category_section'] = '配饰'
        self.assertIn('provenance_category_section_mismatch',
                      policy.check_evidence(plan_out, wrong)['problems'])
        blank = self._good(plan_out)
        blank['provenance']['checks_run'] = ['   ']
        self.assertIn('provenance_checks_run_empty',
                      policy.check_evidence(plan_out, blank)['problems'])

    def test_delivery_gate_is_documented_in_skill_and_templates(self):
        main = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        template = (ROOT / 'references/prompt-templates.md').read_text(encoding='utf-8')
        for token in ('--check-artifacts', 'artifact_check_only', 'evidence/<id>.json'):
            self.assertIn(token, main)
        self.assertIn('--check-artifacts', template)
        self.assertIn('"provenance"', template)


class ArtifactCheckTests(unittest.TestCase):
    """交付目录布局门禁：只按文件名断言承诺过的产物齐不齐，不读像素、不批准。"""

    def build(self, root, scene='social-01', prompt=True, image=True, record=True,
              receipts=True):
        for name in ('scenes', 'evidence', 'receipts'):
            (root / name).mkdir(parents=True, exist_ok=True)
        for name in ('anchor.md', 'scene-answers.md', 'audit.md'):
            (root / name).write_text('SYNTHETIC\n', encoding='utf-8')
        if prompt:
            (root / 'scenes' / (scene + '.txt')).write_text('SYNTHETIC PROMPT\n', encoding='utf-8')
        if image:
            (root / 'scenes' / (scene + '.png')).write_bytes(b'SYNTHETIC-PNG')
        if record:
            (root / 'evidence' / (scene + '.json')).write_text('{"items": {}}', encoding='utf-8')
        if receipts:
            (root / 'receipts' / (scene + '.json')).write_text('{"request_id": "SYNTHETIC"}',
                                                               encoding='utf-8')
        return root

    def run_cli(self, *args):
        return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / 'review_policy.py'),
                               *map(str, args)], capture_output=True, text=True)

    def test_complete_layout_passes_but_stays_artifact_only(self):
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            verdict = policy.check_artifacts(self.build(Path(tmp)))
            self.assertEqual(verdict['problems'], [], verdict['problems'])
            self.assertTrue(verdict['release_allowed'])
            self.assertEqual(verdict['state'], 'artifact_check_only')
            self.assertIn('is not an approval', verdict['limitations'])

    def test_prompt_only_or_record_only_layouts_block(self):
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            base = Path(tmp)
            no_prompt = ' | '.join(policy.check_artifacts(
                self.build(base / 'a', prompt=False, receipts=False))['problems'])
            self.assertIn('prompt_missing:social-01', no_prompt)
            self.assertIn('empty_dir:receipts', no_prompt)
            no_record = ' | '.join(policy.check_artifacts(
                self.build(base / 'b', record=False))['problems'])
            self.assertIn('evidence_missing:social-01', no_record)

    def test_images_without_any_record_are_named_not_collapsed(self):
        """只丢几张 PNG 是这次实跑的真实违约：问题码要指到具体场景。"""
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            root = self.build(Path(tmp), prompt=False, record=False)
            joined = ' | '.join(policy.check_artifacts(root)['problems'])
            self.assertIn('prompt_missing:social-01', joined)
            self.assertIn('evidence_missing:social-01', joined)

    def test_unreadable_record_and_missing_dir_block(self):
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            root = self.build(Path(tmp))
            (root / 'evidence' / 'social-01.json').write_text('{not json', encoding='utf-8')
            self.assertIn('evidence_unreadable:social-01',
                          policy.check_artifacts(root)['problems'])
            self.assertIn('delivery_dir_missing',
                          policy.check_artifacts(Path(tmp) / 'absent')['problems'])

    def test_scene_id_limits_the_check(self):
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            root = self.build(Path(tmp))
            (root / 'evidence' / 'detail-02.json').write_text('{}', encoding='utf-8')
            self.assertIn('prompt_missing:detail-02', policy.check_artifacts(root)['problems'])
            self.assertEqual(policy.check_artifacts(root, 'social-01')['problems'], [])

    def test_cli_check_artifacts_exit_codes(self):
        with tempfile.TemporaryDirectory(prefix='synthetic-ecom-art-') as tmp:
            root = self.build(Path(tmp))
            ok = self.run_cli('--check-artifacts', root)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn('"state": "artifact_check_only"', ok.stdout)
            (root / 'scenes' / 'social-01.txt').unlink()
            fail = self.run_cli('--check-artifacts', root)
            self.assertEqual(fail.returncode, 1, fail.stdout)
            self.assertIn('prompt_missing:social-01', fail.stdout)
            conflict = self.run_cli('--check-artifacts', root,
                                    '--check-evidence', root / 'evidence' / 'social-01.json')
            self.assertEqual(conflict.returncode, 2, conflict.stdout + conflict.stderr)
            stray = self.run_cli('--check-artifacts', root, '--subtype', 'ring')
            self.assertEqual(stray.returncode, 2, stray.stdout + stray.stderr)
            orphan = self.run_cli('--category', 'bags', '--presentation', 'product',
                                  '--scene-id', 'social-01')
            self.assertEqual(orphan.returncode, 2, orphan.stdout + orphan.stderr)

class ImageHelperTests(unittest.TestCase):
    def setUp(self):
        if sys.version_info < (3, 11):
            self.skipTest('pixel path requires Python >= 3.11 (pinned Pillow candidate)')
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Pillow unavailable: synthetic image tests not run')
        self.Image = Image
        self.temp = tempfile.TemporaryDirectory(prefix='synthetic-ecom-helper-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.blue = self.root / 'blue.png'
        self.red = self.root / 'red.png'
        Image.new('RGB', (20, 20), (80, 140, 220)).save(self.blue)
        Image.new('RGB', (20, 20), (220, 40, 40)).save(self.red)

    def run_helper(self, name, *args):
        return subprocess.run([sys.executable, '-B', str(ROOT / 'scripts' / name),
                               *map(str, args)], capture_output=True, text=True)

    def test_whitespace_pass_fail_usage_and_missing_file(self):
        for path, extra, expected in ((self.blue, [], 0), (self.red, [], 1),
                                      (self.blue, ['--x0', '2'], 2),
                                      (self.root / 'absent.png', [], 3)):
            with self.subTest(expected=expected):
                self.assertEqual(self.run_helper('whitespace_gate.py', path, *extra).returncode,
                                 expected)

    def test_probe_is_not_a_pass_decision(self):
        result = self.run_helper('whitespace_gate.py', self.red, '--probe')
        self.assertEqual(result.returncode, 0)
        self.assertNotIn('判定：通过', result.stdout)

    def test_sampling_does_not_prove_all_pixels(self):
        image = self.Image.open(self.blue)
        image.putpixel((1, 1), (220, 40, 40))
        image.save(self.blue)
        self.assertEqual(self.run_helper('whitespace_gate.py', self.blue, '--step', '4').returncode, 0)
        self.assertEqual(self.run_helper('whitespace_gate.py', self.blue, '--step', '1').returncode, 1)

    def test_compose_preserves_order_and_expected_geometry(self):
        out = self.root / 'montage.png'
        result = self.run_helper('compose_crops.py', self.blue, self.red, '--height', '32', '--out', out)
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.Image.open(out) as image:
            self.assertEqual(image.size, (76, 32))
            self.assertEqual(image.getpixel((1, 1)), (80, 140, 220))
            self.assertEqual(image.getpixel((75, 1)), (220, 40, 40))

    def test_compose_guide_invalid_input_and_missing_file(self):
        self.assertEqual(self.run_helper('compose_crops.py', self.blue, self.red,
                                         '--guide-only').returncode, 0)
        self.assertEqual(self.run_helper('compose_crops.py', self.blue,
                                         '--guide-only').returncode, 2)
        self.assertEqual(self.run_helper('compose_crops.py', self.blue, self.root / 'missing.png',
                                         '--out', self.root / 'out.png').returncode, 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report')
    ns = parser.parse_args()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls)
                               for cls in (RoutingTests, PackageTests, EnvironmentGateTests,
                                           EvidenceCheckTests, ArtifactCheckTests,
                                           ImageHelperTests))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    summary = {'local_only': True, 'model_calls': 0, 'visual_quality_tested': False,
               'startup_interaction_tested': False, 'open_ended_visual_detection_tested': False,
               'actual_human_approval_tested': False, 'tests_run': result.testsRun,
               'skipped': len(result.skipped), 'failures': len(result.failures),
               'errors': len(result.errors), 'passed': result.wasSuccessful(),
               'details': stream.getvalue()}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if ns.report:
        target = Path(ns.report)
        if not target.parent.is_dir():
            parser.error('report parent must already exist')
        target.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
