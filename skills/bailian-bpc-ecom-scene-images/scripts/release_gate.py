#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local ring-wearing release gate. Python >=3.8, standard library only.

prepare/check never approve. human-release requires an interactive terminal;
no --yes, approval JSON import, model decision, or automatic fallback exists.
TTY is an operational barrier, NOT authenticated identity or tamper resistance.
Agents must not simulate terminal input or create human approvals.
See references/human-review.md. Exit: 0 prepared/exported, 1 blocked, 2 usage.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import tempfile

REQUIRED = {
    'product_consistency', 'wearing_attachment', 'finger_position',
    'human_anatomy', 'text', 'watermark', 'composition',
}
ROLES = ('image', 'anchor', 'requirements', 'audit', 'hand', 'ring', 'checks')


class Blocked(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Blocked(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n',
                          encoding='utf-8')


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_inputs(requirements, checks):
    require(isinstance(requirements, dict) and isinstance(checks, dict),
            'requirements/checks must be objects')
    require(requirements.get('scope') == 'ring_worn', 'scope must be ring_worn')
    require(text(requirements.get('confirmation_reference')),
            'missing confirmed requirements reference (not identity verification)')
    count = requirements.get('expected_inserted_fingers')
    require(type(count) is int and 1 <= count <= 5, 'invalid expected finger count')
    require('position_expected' in requirements, 'missing position_expected; only explicit null means unrestricted')
    position = requirements['position_expected']
    require(position is None or text(position), 'invalid position_expected')
    specs = requirements.get('required_items')
    require(isinstance(specs, dict) and REQUIRED <= set(specs),
            'missing mandatory necessary items')
    for name, spec in specs.items():
        require(text(name) and isinstance(spec, dict) and text(spec.get('requirement')),
                'each necessary item needs its confirmed requirement')
        require(type(spec.get('allow_not_applicable', False)) is bool,
                'allow_not_applicable must be boolean')
    for name in ('product_consistency', 'wearing_attachment', 'human_anatomy', 'composition'):
        require(specs[name].get('allow_not_applicable', False) is False,
                name + ' cannot be exempted for a ring-wearing image')
    require(not position or specs['finger_position'].get('allow_not_applicable', False) is False,
            'confirmed finger position cannot be exempted')
    require(isinstance(checks.get('items'), dict), 'checks.items must be an object')
    return specs


def validate_packet(packet_path, require_clear=False):
    packet_path = Path(packet_path).resolve()
    packet = load(packet_path)
    require(isinstance(packet, dict) and packet.get('schema') == 'ring-review/v1',
            'unsupported review packet')
    require(packet.get('state') == 'pending_human_review',
            'packet is not a pending review; imported approval is not accepted')
    require(set(packet.get('files', {})) == set(ROLES), 'missing evidence role')
    for role, spec in packet['files'].items():
        require(isinstance(spec, dict), 'invalid file descriptor')
        source = Path(spec['source'])
        snapshot = packet_path.parent / spec['snapshot']
        require(Path(spec['snapshot']).name == spec['snapshot'], 'invalid snapshot path')
        for file in (source, snapshot):
            require(file.is_file() and not file.is_symlink(), role + ': missing regular file')
            require(digest(file) == spec['sha256'], role + ': version/hash mismatch')
    req = load(packet_path.parent / packet['files']['requirements']['snapshot'])
    checks = load(packet_path.parent / packet['files']['checks']['snapshot'])
    specs = validate_inputs(req, checks)
    if require_clear:
        require(set(specs) <= set(checks['items']), 'missing necessary check')
        for name, item in checks['items'].items():
            require(isinstance(item, dict), name + ': invalid check')
            require(item.get('source') == 'host_observation',
                    name + ': model output is not an independent observation')
            require(text(item.get('evidence')), name + ': missing visible evidence')
            status = item.get('status')
            allowed_na = name in specs and specs[name].get('allow_not_applicable') is True
            require(status == 'pass' or (status == 'not_applicable' and allowed_na),
                    name + ': rejected/uncertain/unverified or unauthorized exemption')
    return packet, req, checks


def prepare(ns):
    out = Path(ns.out_dir).absolute()
    require(out.parent.is_dir() and not out.exists(), 'review directory needs an existing parent and new name')
    sources = {role: Path(getattr(ns, role)).absolute() for role in ROLES}
    for role, path in sources.items():
        require(path.is_file() and not path.is_symlink() and path.stat().st_size > 0,
                role + ': missing/nonregular/empty input')
    require(sources['audit'].name.startswith('audit-input-'),
            '--audit-input must be a per-image immutable audit-input-<id>-v<version> snapshot, not the shared audit.md')
    validate_inputs(load(sources['requirements']), load(sources['checks']))
    packet = {'schema': 'ring-review/v1', 'state': 'pending_human_review', 'files': {}}
    # Stage then rename: partial packet is never presented as complete.
    with tempfile.TemporaryDirectory(prefix='.review-stage-', dir=str(out.parent)) as temp:
        stage = Path(temp) / 'packet'
        stage.mkdir()
        for role, path in sources.items():
            name = role + path.suffix.lower()
            shutil.copyfile(str(path), str(stage / name))
            value = digest(stage / name)
            require(digest(path) == value, role + ': input changed during preparation')
            packet['files'][role] = {'source': str(path), 'snapshot': name, 'sha256': value}
        save(stage / 'packet.json', packet)
        stage.rename(out)
    print(json.dumps({'packet': str(out / 'packet.json'), 'state': 'pending_human_review',
                      'release_allowed': False}, ensure_ascii=False))


def ask(prompt):
    value = input(prompt).strip()
    require(bool(value), 'empty answer; release blocked')
    return value


def human_release(ns):
    # No reading approvals from a pipe, JSON file, CLI flag or environment.
    require(sys.stdin.isatty() and sys.stdout.isatty(),
            'human-release requires the human reviewer\'s interactive terminal; no automated fallback')
    packet_path = Path(ns.packet).resolve()
    packet, req, checks = validate_packet(packet_path, require_clear=True)
    version = digest(packet_path)
    out = Path(ns.out_dir).absolute()
    require(out.parent.is_dir() and not out.exists(), 'export needs an existing parent and new directory name')
    print('人工终审：请先独立查看锚、需求、整图、整只佩戴手和戒指局部，再查看 audit/模型回答。')
    print('TTY 不证明真实身份；Agent 不得代填，不得模拟本交互。缺证、存疑、明确跨套均应退出。')
    for role in ROLES:
        print(role + ': ' + str(packet_path.parent / packet['files'][role]['snapshot']))
    print('图 SHA256: ' + packet['files']['image']['sha256'])
    print('审查包 SHA256: ' + version)
    reviewer = ask('审核者标识（无需敏感个人信息）：')
    require(ask('已先看图独立记录、后看模型回答？输入 YES，否则退出：') == 'YES',
            'independent review order not confirmed')
    count_text = ask('实际穿入戒圈的手指数（整数，无法确定请退出）：')
    require(count_text.isdigit() and int(count_text) == req['expected_inserted_fingers'],
            'actual finger count does not match confirmed structure')
    observations = {
        'actual_inserted_fingers': int(count_text),
        'finger_paths': ask('按画面编号记录指根—指身—指尖的可见路径：'),
        'visible_return_boundaries': ask('戒圈可见左右回转边界、指间隙与遮挡定位（不补隐藏背面）：'),
        'outside_neighbor_evidence': ask('邻指位于圈外的可定位可见证据：'),
    }
    if req.get('position_expected'):
        actual_position = ask('确认手别/指位（必须与要求逐字一致：' + req['position_expected'] + '）：')
        require(actual_position == req['position_expected'], 'required finger position unresolved/mismatched')
        observations['position'] = actual_position
    human_items = {}
    for name, spec in req['required_items'].items():
        print(name + ': ' + spec['requirement'])
        expected = checks['items'][name]['status']
        answer = ask('人工独立结论，输入 PASS 或 NA（有已确认豁免才可NA）；拒绝/存疑请退出：')
        require((answer == 'PASS' and expected == 'pass') or
                (answer == 'NA' and expected == 'not_applicable' and spec.get('allow_not_applicable') is True),
                name + ': human review did not clear necessary item')
        human_items[name] = {'status': expected, 'evidence': ask('人工核验依据（画面位置、观察/不适用理由）：')}
    token = 'APPROVE ' + version
    require(ask('仅批准此版本进入合格图目录，完整输入 ' + token + '：') == token,
            'no exact version-specific human confirmation')
    # Revalidate every original and snapshot after the interactive review.
    validate_packet(packet_path, require_clear=True)
    require(digest(packet_path) == version, 'review packet changed during review')
    receipt = {
        'schema': 'ring-human-release/v1', 'state': 'approved',
        'channel': 'manual_interactive_terminal', 'identity_authenticated': False,
        'reviewer_label': reviewer, 'confirmed_at': datetime.now(timezone.utc).isoformat(),
        'packet_sha256': version, 'image_sha256': packet['files']['image']['sha256'],
        'approval_text': token, 'independent_review_order_confirmed': True,
        'observations': observations, 'human_items': human_items,
        'files': packet['files'],
        'limitations': 'Local workflow receipt, not an authenticated or tamper-proof human identity proof.',
    }
    with tempfile.TemporaryDirectory(prefix='.release-stage-', dir=str(out.parent)) as temp:
        stage = Path(temp) / 'export'
        stage.mkdir()
        evidence = stage / 'evidence'
        evidence.mkdir()
        for role, spec in packet['files'].items():
            target = evidence / spec['snapshot']
            shutil.copyfile(str(packet_path.parent / spec['snapshot']), str(target))
            require(digest(target) == spec['sha256'], role + ': copied evidence mismatch')
        shutil.copyfile(str(packet_path), str(evidence / 'packet.json'))
        require(digest(evidence / 'packet.json') == version, 'copied packet mismatch')
        image = stage / ('approved' + Path(packet['files']['image']['snapshot']).suffix)
        shutil.copyfile(str(evidence / packet['files']['image']['snapshot']), str(image))
        save(stage / 'human-release.json', receipt)
        require(not out.exists(), 'export destination appeared during review; not overwriting')
        stage.rename(out)
    print(json.dumps({'state': 'approved', 'image': str(out / image.name),
                      'receipt': str(out / 'human-release.json')}, ensure_ascii=False))


def main(argv=None):
    parser = argparse.ArgumentParser(description='戒指佩戴图人工终审交付闸门（不调用模型）')
    subs = parser.add_subparsers(dest='command', required=True)
    p = subs.add_parser('prepare', help='准备待人工包，不放行')
    for role in ROLES:
        p.add_argument('--audit-input' if role == 'audit' else '--' + role,
                       dest=role, required=True)
    p.add_argument('--out-dir', required=True)
    p = subs.add_parser('check', help='只检查证据/版本/必要项，永不放行')
    p.add_argument('--packet', required=True)
    p = subs.add_parser('human-release', help='仅真人在交互终端终审并导出')
    p.add_argument('--packet', required=True)
    p.add_argument('--out-dir', required=True)
    ns = parser.parse_args(argv)
    try:
        if ns.command == 'prepare':
            prepare(ns)
        elif ns.command == 'check':
            validate_packet(ns.packet, require_clear=True)
            print(json.dumps({'state': 'pending_human_review', 'release_allowed': False,
                              'checks_clear': True}, ensure_ascii=False))
            return 1  # Even clear checks are not a human approval.
        else:
            human_release(ns)
        return 0
    except (Blocked, OSError, ValueError, KeyError, TypeError, EOFError, KeyboardInterrupt) as exc:
        print(json.dumps({'state': 'blocked', 'release_allowed': False,
                          'reason': str(exc) or 'review cancelled'}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
