"""Verify that the release manifest refers to concrete approved GLB files."""
import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def checked_glb(path):
    blob = path.read_bytes()
    assert struct.unpack_from('<4sII', blob) == (b'glTF', 2, len(blob)), path
    n, label = struct.unpack_from('<I4s', blob, 12)
    assert label == b'JSON' and n % 4 == 0 and 20 + n < len(blob), path
    document = json.loads(blob[20:20 + n])
    assert document.get('asset', {}).get('version') == '2.0', path
    position = set()
    for mesh in document['meshes']:
        for primitive in mesh['primitives']:
            if primitive.get('mode', 4) == 4:
                position.add(primitive['attributes']['POSITION'])
    assert position, path
    extent = [0., 0., 0.]
    for i in position:
        acc = document['accessors'][i]
        assert acc['type'] == 'VEC3' and acc['count'] >= 4, path
        for j, (lo, hi) in enumerate(zip(acc['min'], acc['max'])):
            extent[j] = max(extent[j], hi - lo)
    assert all(n > 0 for n in extent), f'{path} does not have volume bounds'
    return hashlib.sha256(blob).hexdigest()


def main():
    m = json.loads((ROOT / 'manifest.json').read_text())
    assert m['schema'] == 1
    seen_ids = set()
    seen_paths = set()
    for row in m['models']:
        i, name = row['iconId'], row['file']
        assert isinstance(i, int) and 1 <= i <= 120 and i not in seen_ids, row
        assert name not in seen_paths and re.fullmatch(fr'models/{i:03d}-[a-z0-9-]+\.glb', name), row
        assert re.fullmatch(fr'https://florr\.io/petals/{i}(?:_[0-9]+)?\.svg', row['referenceUrl']), row
        assert re.fullmatch('[0-9a-f]{64}', row['referenceSha256']), row
        assert row['frontAxis'] in ('+Z', '-Z', '+Y', '-Y', '+X', '-X'), row
        gates = row['gates']
        assert set(gates) == {'reference', 'geometry', 'render'}, row
        for value in gates.values():
            assert value['passed'] is True and isinstance(value['evidence'], str) and len(value['evidence'].strip()) > 15, row
        assert checked_glb(ROOT / name) == row['sha256'], row
        seen_ids.add(i)
        seen_paths.add(name)
    assert {str(f.relative_to(ROOT)) for f in (ROOT / 'models').glob('*.glb')} == seen_paths
    retained_ids = set()
    for row in m.get('retained', []):
        i, name = row['iconId'], row['file']
        assert i not in seen_ids and i not in retained_ids and row['reason'], row
        assert re.fullmatch(fr'retained/{i:03d}-[a-z0-9-]+\.glb', name), row
        assert checked_glb(ROOT / name) == row['sha256'], row
        retained_ids.add(i)
    assert {str(f.relative_to(ROOT)) for f in (ROOT / 'retained').glob('*.glb')} == {r['file'] for r in m.get('retained', [])}
    variants = set()
    for row in m.get('variants', []):
        i, name = row['iconId'], row['file']
        assert i in seen_ids and name not in variants, row
        assert re.fullmatch(fr'variants/{i:03d}(?:_[0-9]+)?-[a-z0-9-]+\.glb', name), row
        assert re.fullmatch(fr'https://florr\.io/petals/{i}_[0-9]+\.svg', row['referenceUrl']), row
        assert re.fullmatch('[0-9a-f]{64}', row['referenceSha256']), row
        assert {k for k,v in row['gates'].items() if v['passed'] is True and v['evidence']} == {'reference','geometry','render'}, row
        assert checked_glb(ROOT / name) == row['sha256'], row
        variants.add(name)
    assert {str(f.relative_to(ROOT)) for f in (ROOT / 'variants').glob('*.glb')} == variants
    lo, hi = m['expectedIconIdRange']
    expected = set(range(lo, hi + 1))
    excluded_ids = set()
    for row in m.get('excluded', []):
        i = row['iconId']
        assert type(i) is int and i in expected - seen_ids - retained_ids - excluded_ids, row
        assert isinstance(row.get('name'), str) and row['name'].strip(), row
        assert isinstance(row.get('reason'), str) and row['reason'].strip(), row
        assert re.fullmatch(fr'https://florr\.io/petals/{i}(?:_[0-9]+)?\.svg', row['referenceUrl']), row
        excluded_ids.add(i)
    assert seen_ids | retained_ids | excluded_ids == expected, 'Expected every base species to be delivered or explicitly excluded'
    if excluded_ids:
        print(f'{len(excluded_ids)} documented exclusions: {", ".join(map(str, sorted(excluded_ids)))}.')
    print(f'{len(seen_ids)} verified base models, {len(retained_ids)} documented original exception, {len(variants)} verified rarity variants.')


if __name__ == '__main__':
    main()
