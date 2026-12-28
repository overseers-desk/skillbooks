"""An isolated SIFTS draw, with configuration and working data in separate directories."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

PIPE = Path(__file__).resolve().parents[3] / "pipelines/listing-sifts"
sys.path.insert(0, str(PIPE / "lib"))
import registry
import sending
from plan import FACTS


def inspect_draw(config, listing):
    """Read an existing draw. Never draw from or settle a consumer campaign."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+', listing):
        raise ValueError('Invalid listing id')
    work = registry.working_directory(config)
    paths = sending.marks(work, listing)
    if len(paths) != 1:
        raise ValueError('Expected exactly one outstanding draw')
    mark = sending.mark(paths[0])
    header, rows, _ = registry.read(work / 'registry.tsv')
    row, = [dict(zip(header, row)) for row in rows if row[header.index('id')] == listing]
    if row['submission'] == 'sent' or row['removed_by']:
        raise ValueError('Already sent or removed')
    if hashlib.sha256(Path(mark['file']).read_bytes()).hexdigest() != mark['sha256']:
        raise ValueError('Attachment changed')
    return row['route'] if row['route'].startswith(('https://', 'http://')) else row['url']


def draw(root, url):
    config = root / 'settings'
    work = root / 'working data'
    config.mkdir()
    folder = work / 'files' / 'J001-example'
    folder.mkdir(parents=True)
    (folder / 'sample.txt').write_text('Synthetic attachment for a local browser test.\n')
    (config / 'campaign.json5').write_text(json.dumps({
        'values': {'status': ['filed']}, 'working_directory': '../working data', 'id_format': 'J001',
        'value': {'weighs': [{'name': 'quality', 'scale': {'5': 'good'}}]}, 'submissions': {'written': 'files/{id}-*/sample.txt'},
        'sending': {'records': 'proof/{folder}/account.md'}
    }))
    header = ('id date_found date_posted source_name on_behalf_of title location url source '
              'notes_sweep value fit notes_fit removed_by route submission submission_at '
              'submission_session notes_submission status notes_target assay').split()
    row = dict(id='J001', title='Trial', source_name='Fixture', on_behalf_of='Fixture',
               url=url, route=url, value='5', fit='90,90', assay='1', source='example')
    registry.write(work / 'registry.tsv', header, [[row.get(k, '') for k in header]], True)
    env = dict(os.environ, CLAUDE_CODE_SESSION_ID=str(uuid.uuid4()))
    result = subprocess.check_output([sys.executable, PIPE / 'bin/batches.py', config,
                                      'prepare', 'submitter', '--device', 'overseer'], text=True, env=env)
    batch, = sending.marks(work, 'J001') or sys.exit(result)
    mark = sending.mark(batch)
    if mark['session'] != env['CLAUDE_CODE_SESSION_ID'] or mark['account'] != str(work / 'proof/J001-example/account.md'):
        raise ValueError('unexpected draw')
    if inspect_draw(config, 'J001') != url:
        raise ValueError('Unexpected listing address')
    return config, work, env, mark


def record(config, work, env, mark, steps, outcome, note):
    account = Path(mark['account'])
    account.parent.mkdir(parents=True, exist_ok=True)
    lines = [note, '', '| Question | Answer | How reached | Entry |', '|---|---|---|---|']
    for step in steps:
        key = step['key']
        value = FACTS[key] if outcome == 'sent' else 'held'
        lines.append(f"| {step['label']} | {value} | {step['action']} | {key} |")
    account.write_text('\n'.join(lines) + '\n')
    subprocess.run([sys.executable, PIPE / 'bin/submission.py', config, 'J001', outcome, 'now', note],
                   env=env, check=True)
    header, rows, _ = registry.read(work / 'registry.tsv')
    row = dict(zip(header, rows[0]))
    if (row['submission'], row['submission_session']) != (outcome, mark['session']):
        raise RuntimeError('Registration failed')
    if outcome == 'sent' and (mark['sha256'] not in account.read_text().split('---\n')[1]
                              or row['status'] != 'filed'):
        raise RuntimeError('No attachment proof')
    if outcome == 'held' and sending.marks(work, 'J001'):
        raise RuntimeError('Unsettled hold')
