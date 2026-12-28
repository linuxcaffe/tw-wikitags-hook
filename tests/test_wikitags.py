"""on-add_aa-wikitags.py: :tags: in the description become tags, and the text comes back as it was."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / 'on-add_aa-wikitags.py'


def run(*lines):
    r = subprocess.run([sys.executable, str(HOOK)], input=b''.join(l + b'\n' for l in lines), capture_output=True)
    assert r.returncode == 0 and not r.stderr
    return r.stdout


def test_tags_on_add_and_modify():
    new = json.dumps({'description': 'I saw :bob: in the :tool:shed:', 'tags': ['bob']}).encode()
    assert json.loads(run(new))['tags'] == ['bob', 'tool', 'shed']
    assert json.loads(run(b'{"description":"old"}', new))['tags'] == ['bob', 'tool', 'shed']
    assert 'tags' not in json.loads(run(b'{"description":"at 10:30: nothing"}'))


@pytest.mark.parametrize('text', ['party 🎉 café'.encode(), b'old \xed\xa0\xbc\xed\xbe\x89 bytes'])
def test_text_is_never_escaped_or_lost(text):
    out = run(b'{"description":"' + text + b' :fun:"}')
    assert text in out and b'"fun"' in out
