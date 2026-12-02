#!/usr/bin/env python3
"""Read-only arithmetic checks for declared room-package geometry, cuts and editions."""
import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(f"Expected a finite number or fraction, got {value!r}")
    text = str(value).strip()
    parts = text.split()
    if len(parts) == 2:
        whole, remainder = map(Fraction, parts)
        if remainder < 0:
            raise ValueError(f"Invalid mixed fraction: {value!r}")
        return whole - remainder if text.startswith('-') else whole + remainder
    return Fraction(text)


def positive(value, label, zero=False):
    result = number(value)
    if result < 0 or (result == 0 and not zero):
        raise ValueError(f"{label} must be {'nonnegative' if zero else 'positive'}")
    return result


def identity(item):
    value = item['id']
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Each item needs a nonempty text id')
    return value


def profile(item):
    value = item['profile']
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Each cut/frame needs a nonempty profile')
    return value


def rectangle(item):
    return (number(item['x']), number(item['y']),
            positive(item['width'], 'width'), positive(item['height'], 'height'))


def intersects(a, b):
    x, y, w, h = a
    u, v, p, q = b
    return min(x + w, u + p) > max(x, u) and min(y + h, v + q) > max(y, v)


def edges(rect, face):
    x, y, w, h = rect
    return [(x, y, w, face), (x, y + h - face, w, face),
            (x, y + face, face, h - 2 * face),
            (x + w - face, y + face, face, h - 2 * face)]


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def on_segment(a, b, c):
    return cross(a, b, c) == 0 and all(min(a[k], b[k]) <= c[k] <= max(a[k], b[k]) for k in (0, 1))


def segments_intersect(a, b, c, d):
    p, q, r, s = cross(a, b, c), cross(a, b, d), cross(c, d, a), cross(c, d, b)
    if p * q < 0 and r * s < 0:
        return True
    return any((on_segment(a, b, c), on_segment(a, b, d),
                on_segment(c, d, a), on_segment(c, d, b)))


def cut_rows(counter):
    return [{'profile': p, 'length': str(length), 'quantity': count}
            for (p, length), count in sorted(counter.items()) if count]


def check(data):
    if not isinstance(data.get('revision'), str) or not data['revision'].strip():
        raise ValueError('revision must be a nonempty string')
    if data.get('units') not in ('in', 'mm'):
        raise ValueError('units must be in or mm; mixed units are unsupported')
    errors, warnings, coverage, areas, stock = [], [], [], [], []
    required = Counter()
    seen = set()

    def unique(item, scope):
        name = identity(item)
        key = scope, name
        if key in seen:
            raise ValueError(f'Duplicate id {name!r} in {scope}')
        seen.add(key)
        return name

    if data.get('walls'):
        coverage.append('wall bounds, width chains, frames, device/trim and declared keepout collisions')
    else:
        warnings.append('No wall geometry supplied; wall fit was not checked')
    for wall in data.get('walls', []):
        wid = unique(wall, 'walls')
        w = positive(wall['width'], 'wall width')
        h = positive(wall['height'], 'wall height')
        chain = wall.get('width_chain')
        if chain is not None:
            total = sum(positive(v, 'width-chain part', zero=True) for v in chain)
            if total != w:
                errors.append(f'{wid}: width chain totals {total}, wall width is {w}')
        else:
            warnings.append(f'{wid}: no width chain supplied')
        items = {'frames': [], 'devices': []}
        for kind in items:
            for item in wall.get(kind, []):
                name = unique(item, f'{wid} items')
                rect = rectangle(item)
                x, y, rw, rh = rect
                if x < 0 or y < 0 or x + rw > w or y + rh > h:
                    errors.append(f'{wid}/{name}: outside wall bounds')
                face = None
                if kind == 'frames':
                    face = positive(item['face'], 'molding face')
                    if rw <= 2 * face or rh <= 2 * face:
                        errors.append(f'{wid}/{name}: molding leaves no positive clear opening')
                    p = profile(item)
                    required[(p, rw)] += 2
                    required[(p, rh)] += 2
                items[kind].append((name, rect, face))
        for i, (name, rect, _) in enumerate(items['frames']):
            for other, other_rect, _ in items['frames'][i + 1:]:
                if intersects(rect, other_rect):
                    errors.append(f'{wid}: frames {name} and {other} overlap or nest')
        for dname, drect, _ in items['devices']:
            for fname, frect, face in items['frames']:
                if frect[2] > 2 * face and frect[3] > 2 * face:
                    if any(intersects(drect, edge) for edge in edges(frect, face)):
                        errors.append(f'{wid}: device {dname} overlaps molding on {fname}')
        for item in wall.get('keepouts', []):
            name = unique(item, f'{wid} keepouts')
            rect = rectangle(item)
            kinds = item['applies_to']
            if not isinstance(kinds, list) or not kinds or any(k not in items for k in kinds):
                raise ValueError(f'{wid}/{name}: applies_to must contain frames and/or devices')
            for kind in kinds:
                for other, other_rect, _ in items[kind]:
                    if intersects(rect, other_rect):
                        errors.append(f'{wid}: {other} overlaps keepout {name}')

    if data.get('rooms'):
        coverage.append('simple interior polygon floor areas')
    else:
        warnings.append('No room polygon supplied; floor area was not checked')
    for room in data.get('rooms', []):
        rid = unique(room, 'rooms')
        if any(key in room for key in ('holes', 'arcs', 'exclusions')):
            raise ValueError(f'{rid}: holes, arcs and exclusions are unsupported; use a separate explicit area calculation')
        if any(len(point) != 2 for point in room['points']):
            raise ValueError(f'{rid}: polygon vertices must have two coordinates')
        pts = [tuple(map(number, point)) for point in room['points']]
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts.pop()
        if len(pts) < 3:
            raise ValueError(f'{rid}: at least three vertices required')
        n = len(pts)
        segments = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
        invalid = False
        for i, (a, b) in enumerate(segments):
            if a == b:
                invalid = True
            prev = pts[(i - 1) % n]
            # Adjacent backtracking edges overlap despite sharing a vertex.
            if cross(prev, a, b) == 0 and sum((prev[k]-a[k])*(b[k]-a[k]) for k in (0, 1)) > 0:
                invalid = True
            for j in range(i + 1, n):
                if j == i + 1 or (i == 0 and j == n - 1):
                    continue
                if segments_intersect(a, b, *segments[j]):
                    invalid = True
        twice = sum(a[0]*b[1] - b[0]*a[1] for a, b in segments)
        if invalid or twice == 0:
            errors.append(f'{rid}: degenerate or self-intersecting polygon; area not reported')
            continue
        divisor = 144 if data['units'] == 'in' else 1000000
        area = abs(twice) / (2 * divisor)
        areas.append({'id': rid, 'area_exact': str(area), 'area': float(area),
                      'unit': 'sq ft' if data['units'] == 'in' else 'sq m'})

    for item in data.get('extra_cuts', []):
        unique(item, 'extra_cuts')
        count = item['quantity']
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError('cut quantity must be a positive integer')
        required[(profile(item), positive(item['length'], 'cut length'))] += count
    if required:
        coverage.append('long-point rectangular-frame and declared extra-cut quantities')
    if 'boards' in data:
        if not required:
            raise ValueError('Board allocation needs a nonempty required cut schedule')
        coverage.append('declared stock allocation, piece counts, kerf and end allowances')
        allocated = Counter()
        for board in data['boards']:
            bid = unique(board, 'boards')
            length = positive(board['length'], 'stock length')
            kerf = positive(board['kerf'], 'kerf', zero=True)
            allowance = positive(board['end_allowance'], 'end allowance', zero=True)
            cuts = [positive(c, 'cut length') for c in board['cuts']]
            p = profile(board)
            for cut in cuts:
                allocated[(p, cut)] += 1
            used = sum(cuts) + kerf * len(cuts) + (allowance if cuts else 0)
            if used > length:
                errors.append(f'{bid}: cuts plus kerf/end allowance exceed stock by {used-length}')
            stock.append({'id': bid, 'used': str(used), 'remaining': str(length-used)})
        missing, extra = required - allocated, allocated - required
        if missing:
            errors.append('Missing allocated cuts: ' + json.dumps(cut_rows(missing)))
        if extra:
            errors.append('Extra allocated cuts: ' + json.dumps(cut_rows(extra)))
    else:
        warnings.append('No board allocation supplied; stock quantity was not verified')

    if 'edition_values' in data:
        coverage.append('declared language-edition numeric values and revision equality')
        editions = data['edition_values']
        canonical = {key: number(value) for key, value in editions['canonical'].items()}
        if not canonical or len(editions) < 2:
            raise ValueError('edition_values needs canonical values and at least one edition')
        for lang, edition in editions.items():
            if lang == 'canonical':
                continue
            if edition['revision'] != data['revision']:
                errors.append(f'{lang}: edition revision differs from package revision')
            values = {key: number(value) for key, value in edition['values'].items()}
            if values.keys() != canonical.keys():
                errors.append(f'{lang}: numeric field IDs differ from canonical schedule')
            for key in values.keys() & canonical.keys():
                if values[key] != canonical[key]:
                    errors.append(f'{lang}/{key}: {values[key]} differs from canonical {canonical[key]}')
    else:
        warnings.append('No edition values supplied; language consistency was not checked')
    if not coverage:
        raise ValueError('No checkable geometry, cuts or edition values supplied')
    return {'revision': data['revision'], 'units': data['units'],
            'status': 'FAIL' if errors else 'PASS_FOR_DECLARED_CHECKS',
            'checked': coverage, 'errors': errors, 'warnings': warnings,
            'areas': areas, 'required_cuts': cut_rows(required), 'stock': stock,
            'limits': 'No field, PDF/rendering, code-compliance or trade-design verification.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.package.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Root must be an object')
        result = check(data)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        print(json.dumps({'status': 'INVALID_INPUT', 'error': str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
