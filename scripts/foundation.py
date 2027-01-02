"""Build and validate independent dot foundations and product profiles."""
import json
import math
import re
import sys
from pathlib import Path

from palette import HEX, contrast, validate_palette

root = Path(__file__).resolve().parents[1]
tokens = json.loads((root / 'foundation/tokens.json').read_text())
# The generic 2.x roles are consumed before any product accent overrides.
# Validate them before writing outputs; the legacy 1.x checker is separate.
for theme in ('light', 'dark'):
    palette = tokens['colors'][theme]
    roles = {key: palette[key] for key in ('background', 'surface', 'text', 'secondaryText', 'border')}
    roles.update({key: tokens['colors'][key][theme] for key in ('accent', 'onAccent')})
    for key, color in roles.items():
        if not isinstance(color, str) or not HEX.fullmatch(color):
            raise ValueError(f'invalid foundation {theme} {key} color')
    for foreground in ('text', 'secondaryText', 'accent'):
        for background in ('background', 'surface'):
            if contrast(roles[foreground], roles[background]) < 4.5:
                raise ValueError(f'foundation {theme} {foreground} on {background} fails 4.5:1 contrast')
    if contrast(roles['accent'], roles['onAccent']) < 4.5:
        raise ValueError(f'foundation {theme} accent action foreground fails 4.5:1 contrast')
# Every numeric metric emitted to CSS or Swift must be a usable number.
# Python treats bool as int and json.loads accepts NaN/Infinity, so ordinary
# isinstance checks are insufficient. Fail before touching any output.
def validate_number(group, key, value, *, minimum=0, maximum=None, strict=False):
    valid = type(value) in (int, float)
    if valid:
        try:
            valid = math.isfinite(value)
        except OverflowError:
            valid = False
    if valid:
        valid = (value > minimum if strict else value >= minimum)
        valid = valid and (maximum is None or value <= maximum)
    if not valid:
        raise ValueError(f'invalid foundation {group} {key} metric')


for group in ('spacing', 'radius'):
    for key, value in tokens[group].items():
        validate_number(group, key, value)
for key, value in tokens['typography'].items():
    if key.endswith('Size') or key == 'lineHeight':
        validate_number('typography', key, value, strict=True)
    elif key.endswith('Weight'):
        validate_number('typography', key, value, minimum=1, maximum=1000)

minimum_target = tokens['interaction']['minTarget']
if type(minimum_target) is not int or minimum_target < 44:
    raise ValueError('foundation minTarget must be an integer of at least 44')

registry = {}
seen = set()
for path in sorted((root / 'products').glob('*.json')):
    if path.name == "index.json":
        continue

    product = json.loads(path.read_text())
    identity = (product['repository'], product['scope'])
    if (not re.fullmatch(r'[a-z0-9-]+', path.stem) or identity in seen
            or not re.fullmatch(r'Somamill/[\w.-]+', identity[0])
            or not re.fullmatch(r'\.|[\w-]+(?:/[\w-]+)*', identity[1])):
        raise ValueError(f'Invalid or duplicate member in {path.name}')
    seen.add(identity)
    validate_palette(path.stem, product, tokens['colors'], registry)
    if 'mark' in product and (product['mark'] != f'products/{path.stem}.svg'
                              or not (root / product['mark']).is_file()):
        raise ValueError(f'Invalid mark in {path.name}')
    icon = product.get('displayIcon')
    if icon is not None and (not re.fullmatch(r'products/icons/[a-z0-9-]+\.webp', icon)
                             or not (root / icon).is_file()):
        raise ValueError(f'Invalid display icon in {path.name}')
    registry[path.stem] = product

css = ['/* Generated from foundation/tokens.json. */']
for theme in ('light', 'dark'):
    selector = ':root, [data-dot-theme="light"]' if theme == 'light' else '[data-dot-theme="dark"]'
    css.append(selector + ' {')
    colors = tokens['colors'][theme] | {k: tokens['colors'][k][theme] for k in ('accent', 'onAccent')}
    for key, value in colors.items():
        css.append(f'  --dot-{key}: {value};')
    css.append('}')
css.append(':root {')
for group in ('spacing', 'radius'):
    for key, value in tokens[group].items():
        css.append(f'  --dot-{group}-{key}: {value}px;')
for key, value in tokens['typography'].items():
    unit = 'px' if key.endswith('Size') else ''
    css.append(f'  --dot-{key}: {value}{unit};')
css.append('}')
swift = ['// Generated from foundation/tokens.json.', 'public enum DotMetrics {']
for key, value in tokens['spacing'].items():
    swift.append(f'    public static let space{key.title()}: Double = {value}')
for key, value in tokens['radius'].items():
    swift.append(f'    public static let radius{key.title()}: Double = {value}')
swift += [f"    public static let minimumTarget: Double = {tokens['interaction']['minTarget']}", '}']
catalogue = ['# dot. catalogue', '', 'Apps for reading, listening, Japanese study, photography and Mac storage.', '',
             '| App | Find it |', '| --- | --- |']
for product in registry.values():
    name = product['name']
    summary = product.get('summary', '')
    icon = product.get('displayIcon', product.get('mark'))
    image = f'<img src="{icon}" width="24" height="24" alt=""> ' if icon else ''
    links = product.get('publicLinks')
    if links is None:
        url = 'https://github.com/' + product['repository']
        if product['scope'] != '.':
            url += '/tree/main/' + product['scope']
        links = {'Repository': url}
    destinations = ' · '.join(f'[{label}]({url})' for label, url in links.items())
    catalogue.append(f"| {image}**{name}** {summary} | {destinations} |")
catalogue += ['', "[Max’s portfolio](https://github.com/Somamill) also lists his independent projects.", '',
              '[Support and privacy directory](https://github.com/Somamill/Somamill/tree/main/support) · '
              '[日本語](https://github.com/Somamill/Somamill/blob/main/README.ja.md) · '
              '[Deutsch](https://github.com/Somamill/Somamill/blob/main/README.de.md)']
outputs = {
    'foundation/tokens.css': '\n'.join(css) + '\n',
    'Sources/DotFoundation/DotMetrics.swift': '\n'.join(swift) + '\n',
    'products/index.json': json.dumps(registry, indent=2) + '\n',
    'CATALOGUE.md': '\n'.join(catalogue) + '\n',
}
for name, content in outputs.items():
    path = root / name
    if '--check' in sys.argv:
        if not path.exists() or path.read_text() != content:
            raise SystemExit(f'Stale generated asset: {name}')
    else:
        path.write_text(content)
