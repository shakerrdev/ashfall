"""Read-only Legacy v1 preflight and conservation check for normalized test exports."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / 'Configs/Ashfall'
CATALOG = (CFG / 'LegacyCatalog.conf').read_text(encoding='utf8')
DEFAULTS = (CFG / 'Legacy.conf').read_text(encoding='utf8')
RULES = {}
PACKS = {}
for row in re.findall(r'"([^"]+)"', CATALOG):
    key, *rest = row.split('|')
    if key in RULES or key in PACKS:
        raise ValueError(f'duplicate key {key}')
    if len(rest) == 3:
        PACKS[key] = tuple(map(int, rest))
    else:
        kind, cost, profile, label = rest
        if not re.fullmatch('[0-9A-F]{16}',key) or int(cost) <= 0:
            raise ValueError(row)
        RULES[key] = kind, int(cost), profile, label


def audit(snapshot):
    """Report withdrawals required, without choosing which persistent items to move."""
    if snapshot['version'] != 1:
        raise ValueError('unsupported manifest version')
    identities, problems = {}, []

    def visit(items, where, limits, pack=False, personal=False):
        totals, tools = Counter(), set()
        med = set()
        has_kit = personal and any(RULES.get(entry['guid'], ('',))[0] == 'medical' for entry in items)
        for item in items:
            uid, guid = item['id'], item['guid']
            if not uid or uid in identities:
                raise ValueError(f'missing or duplicate identity {uid}')
            identities[uid] = {k:v for k,v in item.items() if k != 'contents'}
            if guid not in RULES:
                problems.append((where, uid, 'unknown'))
                visit(item.get('contents', []), uid, None)
                continue
            kind, cost, profile, label = RULES[guid]
            if personal:
                if has_kit and profile.startswith('med-') and profile not in med and len(med) < 6:
                    med.add(profile)
                elif kind != 'clothing':
                    totals[kind] += cost if kind in ('upper','lower') else 1
                if kind == 'tool':
                    if label in tools:
                        problems.append((where, uid, 'duplicate tool'))
                    tools.add(label)
            elif kind == 'pack':
                totals['packs'] += 1
                if pack:
                    problems.append((where, uid, 'recursive packing'))
            elif kind in ('primary','sidearm'):
                totals['weapons'] += 1
                if pack:
                    totals['cells'] += cost
            else:
                totals['cells'] += cost
            if kind == 'pack':
                cap = dict(zip(('cells','weapons','packs'),PACKS[profile]))
                visit(item.get('contents', []), uid, cap, pack=True)
            elif item.get('contents'):
                problems.append((where, uid, 'review nested contents'))
                visit(item['contents'], uid, None)
        if limits is not None:
            for k, count in sorted(totals.items()):
                maximum = limits.get(k, 1 if personal else 0)
                if count > maximum:
                    problems.append((where, k, f'{count}/{maximum}'))

    for storage in snapshot['stores']:
        category = storage['type']
        if category not in ('personal','ground','cargo'):
            raise ValueError(category)
        cap = storage.get('limits')
        if category == 'personal':
            cap = {'upper':12, 'lower':8, 'tool':12, **(cap or {})}
        elif category == 'cargo' and not cap:
            raise ValueError('missing cargo limits')
        visit(storage['items'], storage['id'], cap, personal=category == 'personal')
    return identities, problems


def compare(before, after):
    left,_ = audit(before)
    right,_ = audit(after)
    return sorted(uid for uid in set(left) | set(right) if left.get(uid) != right.get(uid))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('--after',type=Path)
    args = parser.parse_args()
    original = json.loads(args.snapshot.read_text('utf8'))
    identities, warnings = audit(original)
    print(f'{len(identities)} distinct items')
    for problem in warnings:
        print(*problem)
    changed = []
    if args.after:
        changed = compare(original,json.loads(args.after.read_text('utf8')))
        for uid in changed:
            print('missing, new or modified',uid)
    raise SystemExit(int(bool(warnings or changed)))
