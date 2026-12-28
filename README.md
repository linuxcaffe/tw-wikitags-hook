# tw-wikitags-hook

Adding or modifying a task, with this hook installed, turns

`$ task add help :bob: build the :tool:shed:`

into the equivalent of

`$ task add help :bob: build the :tool:shed: +bob +tool +shed`

(this :tag: format is used by vimwiki (taskwiki), orgmode, ledger (hledger), and.. ?)

The advantages are;

- Multiple tags can be created while writing the description. Often, words from the description are also good candidates for tags, but who wants to write them all twice?

 `task add take the :car: to the :dump: and :sell: it for scrap`

- This type of tag, as part of the description, can be used for several different things by several other applications (see: above); Vimwiki (and therefore taskwiki) recognizes and highlights these as vimwiki :tags:, tagbar can use them as anchors, ledger and hledger can use this sort of embedded tag in queries (as well as maintaining "actual" tag metadata) and who /knows/ how they work in orgmode!?

- There's also valuable information seeing :tags:like: :this: in description text and knowing that means taskwarrior +tags +like +this exist as metadata in the actual task info, even if +tag metadata is not always displayed in various reports, or taskwikis. 


## Emoji tags

An emoji makes a good tag: small, and easy to spot in a report. Give one a word in `~/.task/config/wikitags.rc`,

`wikitags.emoji.fire = 🔥`

and `task add the boiler is on :fire:` adds the tag `🔥` instead of `fire`. The description stays as you typed it, and
`task +🔥` finds it. Words without a line there are tags as before, and so is a `+fire` that you type.

`moji` finds an emoji by its name: `moji fire`, Enter, and it's printed and copied. It works inside a command too:
`task add +$(moji) call the plumber`. Your own words come first. It only has emoji that keep reports lined up, so no flags
or red heart. Choosing needs [fzf](https://github.com/junegunn/fzf); `moji -l fire` lists the matches without it.

## Notes

The hook is `on-add_aa-wikitags.py` since 1.1.0 (it was `on-add_wikitags.py`): `aa-` makes it run before the other hooks, so those that look at tags see these too. `tw -u wikitags` replaces the old file; installed by hand, delete the old one yourself.

(install notes can be found in the script comments.)

