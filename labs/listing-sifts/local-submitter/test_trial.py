"""Offline checks for the decisions that must survive a bad model answer."""
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

import draw
import plan
import trial


def actions(form, keys):
    return [step['action'] for step in plan.validate(plan.fields(form), keys)]


def test_controls():
    assert actions(trial.FORM, trial.EXPECTED) == ['fill'] * 4 + ['attach']
    assert actions(trial.FORM, trial.EXPECTED[::-1]) != ['fill'] * 4 + ['attach']


def test_consent():
    for label in ('Email', 'I agree', 'Resume'):
        form = f'<form><label>{label}<input type="checkbox" required></label></form>'
        for key in [*plan.FACTS, 'skip', 'ask']:
            assert actions(form, [key]) == ['hold']


def test_incomplete():
    with pytest.raises(ValueError):
        actions(trial.FORM, ['first'])


def test_changed_file():
    with TemporaryDirectory() as root:
        config, _, _, mark = draw.draw(Path(root), 'http://127.0.0.1:1/test')
        Path(mark['file']).write_text('changed')
        with pytest.raises(ValueError, match='Attachment changed'):
            draw.inspect_draw(config, 'J001')


def test_ashby_no_form_tag():
    form = """<div class="ashby-application-form-field-entry">
      <label class="ashby-application-form-question-title _required_x">Why here?</label>
      <textarea></textarea></div>"""
    assert actions(form, ['skip']) == ['hold']


def test_greenhouse_file():
    form = """<form><div class="field-wrapper"><span class="label">Resume/CV *</span>
      <label for="cv">Attach</label><input id="cv" type="file"></div></form>"""
    assert actions(form, ['resume']) == ['attach']

def test_bad_keys():
    with pytest.raises(ValueError):
        actions(trial.FORM, ['invented'] * len(trial.EXPECTED))
