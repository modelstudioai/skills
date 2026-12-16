#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plan category checks and structurally verify review records, from confirmed inputs only.

No images, no network, no approval. Python >=3.8, standard library.
Exit 0: plan emitted or check clean; 1: record or artifact check blocked; 2: invalid inputs.
A plan is never a visual pass, and a record check never proves the image is correct:
both only prove that required checks were declared and that their records are complete
and self-consistent.
"""
import argparse
import json
from pathlib import Path

CATEGORIES = {
    'accessories': '配饰', 'apparel': '服装',
    'footwear': '鞋子', 'bags': '包包',
}
PRESENTATIONS = ('product', 'flat_lay', 'mannequin', 'worn', 'held')
ACCESSORIES = ('ring', 'earrings', 'necklace', 'bracelet', 'watch',
               'eyewear', 'hair_accessory', 'belt', 'scarf', 'other')
# 恒定项：任何品类、任何展示方式都成立。
COMMON = ['product_consistency', 'product_count', 'components_and_connections',
          'attachment_or_support', 'watermark', 'composition', 'open_ended_anomalies']
# 条件项：只在本次确实适用时进入必要项，不适用时在审计写原因。
# 文字白名单不默认强制——素面发卡、纯色帽子、无字样陈列图本来就没有可逐字核对的对象，
# 硬要求这一项只会逼出"正常"式伪填。水印仍然恒定：模型可能凭空加字或加水印。
CONDITIONAL = {
    'text_whitelist': 'legible text expected from the anchor or the brief',
    'human_anatomy': 'a person is visible in this scene',
    'specified_model_appearance': 'the user supplied a model image',
    'mannequin_structure_and_support': 'a mannequin or form is used',
}
CATEGORY_ITEMS = {
    'accessories': ['accessory_components', 'accessory_contact_path'],
    'apparel': ['silhouette_and_cut', 'fabric_and_pattern', 'closures_and_pockets',
                'garment_body_or_support_relation'],
    'footwear': ['shoe_shape_and_parts', 'confirmed_single_or_pair',
                 'left_right_and_foot_or_support_relation'],
    'bags': ['bag_shape_and_parts', 'confirmed_handle_and_strap_count',
             'carrying_or_support_contact_path'],
}


def plan(category, presentation, subtype=None, has_person=False,
         human_review=False, specified_model=False, ring_attachment=None,
         has_text=False):
    if category not in CATEGORIES or presentation not in PRESENTATIONS:
        raise ValueError('unknown category/presentation; use confirmed canonical inputs')
    if category == 'accessories' and subtype not in ACCESSORIES:
        raise ValueError('accessories require a confirmed subtype, including ring or explicit other')
    if category != 'accessories' and subtype is not None:
        raise ValueError('subtype is an accessories-only route field')
    if not all(type(v) is bool for v in (has_person, human_review, specified_model)):
        raise ValueError('person/review/model flags must be boolean')
    if type(has_text) is not bool:
        raise ValueError('has_text must be boolean')
    person = has_person or presentation in ('worn', 'held')
    if specified_model and not person:
        raise ValueError('specified model requires a human in this scene')
    is_ring = category == 'accessories' and subtype == 'ring'
    if ring_attachment not in (None, 'worn', 'not_worn'):
        raise ValueError('ring attachment must be confirmed worn or not_worn')
    if not is_ring and ring_attachment is not None:
        raise ValueError('ring attachment is a ring-only route field')
    if is_ring:
        if presentation == 'mannequin' and ring_attachment is None:
            raise ValueError('mannequin ring requires confirmed --ring-attachment worn/not_worn')
        if ring_attachment is None:
            ring_attachment = 'worn' if presentation == 'worn' else 'not_worn'
        if presentation == 'worn' and ring_attachment != 'worn':
            raise ValueError('worn presentation conflicts with not_worn ring attachment')
        if presentation not in ('worn', 'mannequin') and ring_attachment == 'worn':
            raise ValueError('actual wearing requires worn or mannequin presentation')
    ring_worn = is_ring and ring_attachment == 'worn'
    # Explicit other is not proof it is non-ring; confirm its custom checks first.
    custom_review = category == 'accessories' and subtype == 'other' and presentation in ('worn', 'held')
    if ring_worn:
        route, reason = 'ring_worn_human_gate', '戒指佩戴：沿用独立真人终审与ring_worn导出闸门'
    elif human_review or custom_review:
        route, reason = 'category_human_review', '用户要求人工或其他配饰穿戴/手持需要自定义检查'
    else:
        route, reason = 'standard_category_review', '通用与本品类检查；后续有疑点仍须转人工'
    items = COMMON + CATEGORY_ITEMS[category]
    if has_text:
        items += ['text_whitelist']
    if person:
        items += ['human_anatomy']
    if specified_model:
        items += ['specified_model_appearance']
    if presentation == 'mannequin':
        items += ['mannequin_structure_and_support']
    if ring_worn:
        # Legacy gate id also checks a depicted mannequin hand, never human identity.
        if 'human_anatomy' not in items:
            items += ['human_anatomy']
        items += ['inserted_fingers', 'visible_return_boundaries', 'outside_neighbor_evidence']
    return {
        'schema': 'ecom-review-plan/v1', 'state': 'plan_only', 'release_allowed': False,
        'category': category, 'category_label': CATEGORIES[category],
        'subtype': subtype, 'presentation': presentation, 'has_person': person,
        'has_text': has_text,
        'ring_attachment': ring_attachment,
        'wearing_subject': ('mannequin_hand' if presentation == 'mannequin' else 'human') if ring_worn else None,
        'category_reference': 'references/category-checklists.md',
        'category_section': CATEGORIES[category], 'required_checks': items,
        'review_route': route, 'route_reason': reason,
        'requires_human_review': route != 'standard_category_review',
        'release_gate_script': 'scripts/release_gate.py' if ring_worn else None,
        'special_reference': 'references/human-review.md' if ring_worn else None,
        'needs_ring_evidence': ring_worn,
        'quantity_source': 'confirmed_anchor_and_scene_not_hardcoded',
        'conditional_items': CONDITIONAL,
        'open_ended_policy': {
            'required': True,
            'scope': 'whole_image_and_relevant_context',
            'unlisted_clear_anomaly': 'reject',
            'uncertain_or_missing_evidence': 'hold_for_human_review',
            'scan_not_completed': 'not_verified_do_not_release',
            'record': 'audit.md: location, evidence, violated_requirement, status, review_gap',
            'limitations': 'Required review plan only; not an anomaly detector or a visual pass.',
        },
        'limitations': 'Only confirmed-input routing; not classification, visual audit, approval, or permission to call models.',
    }


SCAN_STATUSES = ('completed', 'partial', 'not_performed')
ITEM_STATUSES = ('pass', 'fail', 'uncertain', 'not_verified', 'not_applicable_with_reason')
OPEN_ENDED_FIELDS = ('status', 'method', 'scope_whole_image',
                     'scope_relevant_context', 'limitations')
OPEN_ENDED_FINDING_FIELDS = ('location', 'evidence', 'violated_requirement',
                             'status', 'review_gap')
# A rule set that was never loaded cannot be enforced, and a checkbox in prose gets skipped.
# Provenance makes "which category section did you actually read, which checks did you run"
# a required part of the record, so omission fails the gate instead of passing silently.
PROVENANCE_FIELDS = ('category_section', 'checks_run')


def check_evidence(plan_out, evidence):
    """Structurally verify one scene's review record against its plan.

    This is the missing enforcement layer: the plan declares open_ended_anomalies as
    required, and this proves a record was actually written, that every required check
    has a status, that "not applicable" carries a reason, and that the open-ended scan
    covers whole image plus relevant context. It cannot see the image and never approves
    anything; a clean result means the record is complete, not that the image is correct.
    """
    problems = []
    records = (evidence or {}).get('items')
    if not isinstance(records, dict):
        records = {}
        problems.append('items_block_missing')
    for name in plan_out['required_checks']:
        rec = records.get(name)
        if not isinstance(rec, dict) or rec.get('status') not in ITEM_STATUSES:
            problems.append('missing_or_invalid_record:' + name)
            continue
        status = rec['status']
        if status == 'fail':
            problems.append('required_item_failed:' + name)
        elif status in ('uncertain', 'not_verified'):
            problems.append('required_item_unresolved:' + name)
        elif status == 'not_applicable_with_reason' and not str(rec.get('reason', '')).strip():
            problems.append('not_applicable_without_reason:' + name)

    scan = (evidence or {}).get('open_ended')
    if not isinstance(scan, dict):
        problems.append('open_ended_record_missing')
        scan = {}
    for field in OPEN_ENDED_FIELDS:
        if field not in scan:
            problems.append('open_ended_missing_field:' + field)
    if scan.get('status') is not None and scan.get('status') not in SCAN_STATUSES:
        problems.append('open_ended_status_unknown')
    if scan.get('status') != 'completed':
        problems.append('open_ended_scan_not_completed')
    elif not (scan.get('scope_whole_image') and scan.get('scope_relevant_context')):
        problems.append('open_ended_scope_incomplete')
    if not str(scan.get('method', '')).strip():
        problems.append('open_ended_method_empty')
    findings = scan.get('findings')
    if not isinstance(findings, list):
        problems.append('open_ended_findings_not_a_list')
    else:
        for index, finding in enumerate(findings):
            if not isinstance(finding, dict) or any(k not in finding for k in OPEN_ENDED_FINDING_FIELDS):
                problems.append('open_ended_finding_fields:' + str(index))
            elif finding.get('status') in ('rejected', 'pending_human'):
                problems.append('open_ended_finding_unresolved:' + str(index))

    if plan_out['requires_human_review']:
        human = (evidence or {}).get('human')
        if not isinstance(human, dict) or human.get('performed') is not True \
                or not str(human.get('record', '')).strip():
            problems.append('human_review_required_but_not_recorded')

    provenance = (evidence or {}).get('provenance')
    if not isinstance(provenance, dict):
        problems.append('provenance_missing')
    else:
        if str(provenance.get('category_section', '')).strip() != plan_out['category_section']:
            problems.append('provenance_category_section_mismatch')
        checks_run = provenance.get('checks_run')
        if not isinstance(checks_run, list) \
                or not [entry for entry in checks_run if str(entry).strip()]:
            problems.append('provenance_checks_run_empty')

    return {
        'schema': 'ecom-evidence-check/v1',
        'state': 'record_check_only',
        'category': plan_out['category'],
        'required_checks': list(plan_out['required_checks']),
        'provenance_fields': list(PROVENANCE_FIELDS),
        'problems': problems,
        'release_allowed': not problems,
        'limitations': ('Record completeness and consistency only. Not a visual detector, '
                        'not an approval, and not proof the image matches the product.'),
    }


# Delivery layout promised by SKILL.md section 5. Names only: this never opens an image.
ARTIFACT_ROOT_FILES = ('anchor.md', 'scene-answers.md', 'audit.md')
ARTIFACT_DIRS = ('receipts', 'scenes', 'evidence')
IMAGE_SUFFIXES = ('.png', '.jpg', '.jpeg', '.webp')


def discover_scene_ids(root):
    """Collect scene ids from any per-scene artifact, whichever exists.

    Images count as evidence a scene exists: dumping only PNGs is the exact failure this gate
    was added for, so the id must still be reported instead of collapsing into one vague code.
    """
    ids = set()
    if (root / 'evidence').is_dir():
        ids.update(path.stem for path in (root / 'evidence').glob('*.json'))
    if (root / 'scenes').is_dir():
        ids.update(path.stem for path in (root / 'scenes').glob('*.txt'))
        for suffix in IMAGE_SUFFIXES:
            ids.update(path.stem for path in (root / 'scenes').glob('*' + suffix))
    return sorted(ids)


def check_artifacts(root, scene_id=None):
    """Structurally verify the promised delivery layout of one directory.

    This is the enforcement layer for artifacts a Markdown-only audit cannot prove: the
    per-scene prompt, the receipts, and the machine-readable review record. It only looks at
    file names and whether a JSON record parses. It never reads pixels, never judges content,
    and never approves a release: clean means the promised files exist, not that they are right.
    """
    root = Path(root)
    if not root.is_dir():
        return {
            'schema': 'ecom-artifact-check/v1', 'state': 'artifact_check_only',
            'scene_ids': [], 'problems': ['delivery_dir_missing'], 'release_allowed': False,
            'limitations': ('File-name layout only. Does not read images, does not judge '
                            'record content, and is not an approval.'),
        }
    problems = []
    for name in ARTIFACT_ROOT_FILES:
        if not (root / name).is_file():
            problems.append('missing_file:' + name)
    for name in ARTIFACT_DIRS:
        base = root / name
        if not base.is_dir():
            problems.append('missing_dir:' + name)
        elif not any(path.is_file() for path in base.rglob('*')):
            problems.append('empty_dir:' + name)
    scene_ids = [scene_id] if scene_id else discover_scene_ids(root)
    if not scene_ids:
        problems.append('no_scene_ids_discovered')
    for identifier in scene_ids:
        if not (root / 'scenes' / (identifier + '.txt')).is_file():
            problems.append('prompt_missing:' + identifier)
        if not any((root / 'scenes' / (identifier + suffix)).is_file()
                   for suffix in IMAGE_SUFFIXES):
            problems.append('image_missing:' + identifier)
        record = root / 'evidence' / (identifier + '.json')
        if not record.is_file():
            problems.append('evidence_missing:' + identifier)
            continue
        try:
            with record.open(encoding='utf-8') as handle:
                parsed = json.load(handle)
        except (OSError, ValueError):
            problems.append('evidence_unreadable:' + identifier)
            continue
        if not isinstance(parsed, dict):
            problems.append('evidence_not_an_object:' + identifier)
    return {
        'schema': 'ecom-artifact-check/v1', 'state': 'artifact_check_only',
        'scene_ids': scene_ids, 'problems': problems, 'release_allowed': not problems,
        'limitations': ('File-name layout only. Does not read images, does not judge record '
                        'content, and is not an approval; pair it with --check-evidence.'),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--category', choices=tuple(CATEGORIES))
    p.add_argument('--presentation', choices=PRESENTATIONS)
    p.add_argument('--subtype', choices=ACCESSORIES)
    p.add_argument('--has-person', action='store_true')
    p.add_argument('--human-review', action='store_true')
    p.add_argument('--specified-model', action='store_true')
    p.add_argument('--has-text', action='store_true',
                   help='legible text is expected from the anchor or the brief; otherwise '
                        'text_whitelist is not a required item')
    p.add_argument('--ring-attachment', choices=('worn', 'not_worn'),
                   help='ring only; mandatory for mannequin: confirmed actual wearing or display')
    p.add_argument('--check-evidence', metavar='FILE',
                   help='instead of emitting a plan, structurally verify this JSON review record')
    p.add_argument('--check-artifacts', metavar='DIR',
                   help='instead of emitting a plan, verify the promised delivery layout of '
                        'this directory: file names only, no image reading, no approval')
    p.add_argument('--scene-id',
                   help='with --check-artifacts, limit the layout check to one scene id')
    ns = p.parse_args(argv)
    if ns.check_artifacts:
        if ns.check_evidence:
            p.error('--check-evidence and --check-artifacts are mutually exclusive')
        for unused in ('subtype', 'ring_attachment'):
            if getattr(ns, unused) is not None:
                p.error('--%s is not part of the artifact layout check' % unused)
        for flag in ('has_person', 'human_review', 'specified_model', 'has_text'):
            if getattr(ns, flag):
                p.error('--%s is not part of the artifact layout check' % flag.replace('_', '-'))
        verdict = check_artifacts(ns.check_artifacts, ns.scene_id)
        print(json.dumps(verdict, ensure_ascii=False, indent=2))
        return 0 if verdict['release_allowed'] else 1
    if ns.scene_id:
        p.error('--scene-id is only used with --check-artifacts')
    if ns.category is None or ns.presentation is None:
        p.error('--category and --presentation are required unless --check-artifacts is used')
    try:
        result = plan(ns.category, ns.presentation, ns.subtype, ns.has_person,
                      ns.human_review, ns.specified_model, ns.ring_attachment, ns.has_text)
    except ValueError as exc:
        p.error(str(exc))
    if ns.check_evidence:
        try:
            with open(ns.check_evidence, encoding='utf-8') as handle:
                evidence = json.load(handle)
        except (OSError, ValueError) as exc:
            p.error('cannot read evidence file: %s' % exc)
        verdict = check_evidence(result, evidence)
        print(json.dumps(verdict, ensure_ascii=False, indent=2))
        return 0 if verdict['release_allowed'] else 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
