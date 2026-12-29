"""on-add_aa-wikitags.py: :tags: in the description become tags, and the text comes back as it was."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / 'on-add_aa-wikitags.py'


@pytest.fixture(autouse=True)
def config(tmp_path, monkeypatch):
    """Never the real ~/.task. config('text') writes wikitags.rc"""
    monkeypatch.setenv('TW_TASK_DIR', str(tmp_path))
    (tmp_path / 'config').mkdir()
    return lambda text: (tmp_path / 'config/wikitags.rc').write_text(text, encoding='utf-8')


def run(*lines, **env):
    r = subprocess.run([sys.executable, str(HOOK)], input=b''.join(l + b'\n' for l in lines), capture_output=True, env={**os.environ, **env})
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


def tags(description, **env):
    return json.loads(run(json.dumps({'description': description, 'tags': ['fire']}).encode(), **env))['tags']


def test_a_word_of_yours_becomes_an_emoji(config):
    config('# a comment\nwikitags.emoji.fire = 🔥   # hot\nwikitags.emoji.Seed=🌱\nwikitags.emoji.two = 🌱 🔥\nwikitags.emoji.none =\nnonsense\n')
    assert tags('on :fire: and :Seed:car: :fire: :two: :none:') == ['fire', '🔥', '🌱', 'car', 'two', 'none'], 'a tag typed as +fire is left alone'
    assert tags(':fire:', LC_ALL='C') == ['fire', '🔥']
    assert '"on :fire:"' in run(b'{"description":"on :fire:"}').decode(), 'the text stays'


def test_the_examples_that_come_with_it(config):
    text = (HOOK.parent / 'wikitags.rc').read_text(encoding='utf-8')
    config(text)
    assert tags(':seed:') == ['fire', 'seed'], 'an update changes nobody\'s tags'
    config(text.replace('# wikitags.emoji.', 'wikitags.emoji.'))
    assert tags(':seed: :fire:') == ['fire', '🌱', '🔥']


def moji(*args, path='/usr/bin:/bin', **env):
    return subprocess.run([sys.executable, str(HOOK.parent / 'moji'), *args], capture_output=True, encoding='utf-8',
                          stdin=subprocess.DEVNULL, env={**os.environ, 'PATH': str(path), **env})


def test_moji_lists_your_words_first(config):
    config('wikitags.emoji.hot = 🔥\n')
    out = moji('-l').stdout.splitlines()
    assert out[0] == '🔥  :hot:' and '🌱  seedling (garden)' in out and len(out) > 900
    assert not [l for l in out if l[0] in '❤☎✈〈']
    assert moji('-l', 'spool', 'thread', LC_ALL='C').stdout == '🧵  spool of thread\n'
    assert moji('-l', 'xyzzy').returncode == 1
    names = [l.split()[0] for l in out[1:]]
    assert len(names) == len(set(names)), 'each once'
    assert '🔥' in moji('-l', 'urgent').stdout and moji('-l', 'car').stdout.splitlines()[0] == '🚗  automobile (car drive travel)'


def test_moji_in_a_command(tmp_path):
    """Only the emoji on stdout, the clipboard left alone, and nothing at all without fzf"""
    fzf = tmp_path / 'fzf'
    fzf.write_text('#!/bin/sh\ncase "$*" in *--exact*) exit 2;; esac      # bits of words are enough\n/bin/grep seedling\n')
    fzf.chmod(0o755)
    (tmp_path / 'xclip').write_text(f'#!/bin/sh\ntouch {tmp_path}/COPIED\n')
    (tmp_path / 'xclip').chmod(0o755)
    r = moji(path=tmp_path)
    assert (r.stdout, r.returncode) == ('🌱\n', 0) and not (tmp_path / 'COPIED').exists()
    fzf.unlink()
    r = moji('fire', path=tmp_path)
    assert r.stdout == '' and r.returncode == 1
