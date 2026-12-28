#!/usr/bin/env python3
import os as _os_timing, time as _time_module
if _os_timing.environ.get('TW_TIMING'):
    import atexit as _atexit
    _t0 = _time_module.perf_counter()

    def _report_timing(_f=__file__):
        elapsed = (_time_module.perf_counter() - _t0) * 1000
        import os.path as _osp
        print(f"[timing] {_osp.basename(_f)}: {elapsed:.1f}ms", file=__import__('sys').stderr)

    _atexit.register(_report_timing)

## version 1.2.0
# aa- in the name: hooks run in filename order, and this one goes first, so the hooks that look at
# tags (need-priority, gittw) see the ones written in the description
import json
import os
import re
import sys

# licenced under the M.I.T. licence (do what you will, don't blame me)
# Adds the ability to create inline tags from description text 

# inspired by https://gist.github.com/wbsch/164757889ba4554df359
# idea and whining by djp
# working code by bqf

# Turns
#    $ task add I saw :bob: in the :tool:shed:
# Into the equivalent of
#    $ task add I saw :bob: in the :tool:shed: +bob +tool +shed
# With "wikitags.emoji.fire = 🔥" in ~/.task/config/wikitags.rc, :fire: adds the tag 🔥, not fire
# This :tag:format: is used by vimwiki (taskwiki), orgmode and  *ledger

### SETUP
# Save (or symlink) this file as
#   ~/.task/hooks/on-add_aa-wikitags.py
# change to that directory:
#   $ cd ~/.task/hooks
# make the script executable:
#   $ chmod +x on-add_aa-wikitags.py
# then create a symlink to that file, to make it an on-modify hook as well:
#   $ ln -s on-add_aa-wikitags.py on-modify_aa-wikitags.py
# so that tags are created whether you are adding OR modifying a task

# UTF-8 in and out, any other byte kept as it is. Text goes back unescaped (ensure_ascii=False): task stores an
# emoji it gets as \ud83c\udf89 as bytes that aren't UTF-8.
for _s in (sys.stdin, sys.stdout):
    _s.reconfigure(encoding='utf-8', errors='surrogateescape')


def emoji_words():
    """{word: emoji} from wikitags.rc; none if it can't be read, and then :fire: is the tag fire"""
    words = {}
    try:
        folder = os.environ.get('TW_TASK_DIR') or os.path.expanduser('~/.task')
        with open(os.path.join(folder, 'config', 'wikitags.rc'), encoding='utf-8', errors='replace') as f:
            for line in f:
                key, _, value = line.partition('#')[0].partition('=')
                key, value = key.strip(), value.split()
                if key.startswith('wikitags.emoji.') and len(value) == 1:
                    words[key[15:].lower()] = value[0]
    except OSError:
        pass
    return words


def add_inline_tags(task):
    inline_tags = re.findall(r"(?:\A| ):([^ ]+):", task['description'])
    words = emoji_words() if inline_tags else {}
    for tags in inline_tags:
       for tag in tags.split(":"):
           tag = words.get(tag.lower(), tag)
           if 'tags' not in task:
              task['tags'] = [tag]
           elif tag not in task['tags']:
              task['tags'].append(tag)

    print(json.dumps(task, ensure_ascii=False))


old = sys.stdin.readline()
new = sys.stdin.readline()

if not new:
    add_inline_tags(json.loads(old))
else:
    add_inline_tags(json.loads(new))
