"""Generate web and TypeScript token exports from the canonical JSON."""
import hashlib
import json
import pathlib
import runpy

repo = pathlib.Path(__file__).resolve().parents[1]
root = repo / 'kit'
token_exports = runpy.run_path(str(root / 'check.py'))['token_exports']

tokens = json.loads((root / 'tokens.json').read_text())
for name, content in token_exports(tokens).items():
    (root / name).write_text(content)

# Documentation policies have their own manifest; token values are unchanged.
policy_files = ('AGENT_DEVELOPMENT.md', 'TOOL_CATALOG.md', 'LOCALIZATION.md',
                'APP_STORE_PLAYBOOK.md', 'TREND_RESEARCH.md', 'LANGUAGES.json')
manifest_path = repo / 'agent-policy/manifest.json'
policy_version = json.loads(manifest_path.read_text())['policyVersion']
manifest = {'schemaVersion': 1, 'policyVersion': policy_version, 'files': {
    name: {'path': 'docs/' + name, 'sha256': hashlib.sha256((repo / 'docs' / name).read_bytes()).hexdigest()}
    for name in policy_files}}
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
