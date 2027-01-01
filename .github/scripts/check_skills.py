""" Checks every skill of `skills/` : its manifest (see `CLAUDE.md`), then its tests, with the dependencies it declares """

import re
import subprocess
import sys

from pathlib import Path

import yaml

SKILLS = Path(__file__).resolve().parents[2] / 'skills'


def check_manifest(folder):
    """ The dependencies declared by the skill of `folder`, and what is wrong with its manifest """
    path = folder / 'SKILL.md'
    if not path.is_file():
        return [], ['SKILL.md is missing']
    match = re.match(r'---\n(.*?)\n---(\n|$)', path.read_text(encoding='utf-8'), re.DOTALL)
    if match is None:
        return [], ['SKILL.md has no front matter']

    manifest = yaml.safe_load(match.group(1)) or {}
    metadata = manifest.get('metadata') or {}
    errors = []
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,63}', folder.name):
        errors.append('the name of the folder is not valid')
    if manifest.get('name') != folder.name:
        errors.append('`name` is not the name of the folder')
    if not manifest.get('description') or not metadata.get('description_fr'):
        errors.append('`description` and `description_fr` are required')
    if not isinstance(metadata.get('version'), int):
        errors.append('`version` must be a number')
    for key in ('entry', 'display'):
        target = metadata.get(key) or (f'skill.py:{folder.name}' if key == 'entry' else None)
        if target is None:
            continue
        file, _, function = target.partition(':')
        source = folder / file
        if not source.is_file() or not re.search(rf'^def {re.escape(function)}\(', source.read_text(encoding='utf-8'), re.M):
            errors.append(f'`{key}` : {target} does not exist')
    if not list(folder.glob('tests/test_*.py')):
        errors.append('it has no test')
    return metadata.get('dependencies') or [], errors


def main():
    folders = sorted(path for path in SKILLS.iterdir() if path.is_dir() and not path.name.startswith(('.', '_')))
    if not folders:
        sys.exit('No skill found')

    failed = []
    for folder in folders:
        print(f'== {folder.name}', flush=True)
        dependencies, errors = check_manifest(folder)
        for error in errors:
            print(f'  {error}', flush=True)
        if not errors:
            if dependencies:
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *dependencies], check=True)
            tests = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-o', 'pythonpath=.', 'tests']
            if subprocess.run(tests, cwd=folder).returncode == 0:
                continue
        failed.append(folder.name)

    if failed:
        sys.exit(f'Failed : {", ".join(failed)}')


if __name__ == '__main__':
    main()
