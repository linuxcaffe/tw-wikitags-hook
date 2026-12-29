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


## Emoji

There are two ways to see an emoji for a tag.

**The tag stays a word, and only shows as an emoji.** This is the one to choose if you have Taskwarrior 2.7 or tw-web: `:car:`
adds the tag `car`, and that's what you type in filters, contexts and settings. Put the symbol in your configuration
(`~/.taskrc`, or a file it includes, not `wikitags.rc`):

`tag.car.indicator=🚗`

It shows in the `tags.indicator` column of a report, and on tw-web's lines. Taskwarrior 2.6 shows its `+` there.

**The tag is an emoji.** This works with any Taskwarrior 2, in every report that shows tags, but then the emoji is what you
filter on. Give it a word in `~/.task/config/wikitags.rc`,

`wikitags.emoji.fire = 🔥`

and `task add the boiler is on :fire:` adds the tag `🔥` instead of `fire`. The description stays as you typed it, and
`task +🔥` finds it. Words without a line there are tags as before, and so is a `+fire` that you type.

`moji` finds an emoji by its name, for either way: `moji car`, Enter, and it's printed and copied. It works inside a
command too: `task config tag.car.indicator $(moji car)`. It knows Unicode's names and some everyday words (`urgent`,
`groceries`), and bits of words are enough: `grn hart`. The words in your `wikitags.rc` come first. It only has emoji that
keep reports lined up, so no flags or red heart. Choosing needs [fzf](https://github.com/junegunn/fzf); `moji -l car` lists
the matches without it, for whole words.

With [tw-tweak](https://github.com/linuxcaffe/tw-tweak), `tw report` picks symbols for tags too: `i` on a `tags.indicator` column
lists your tags.

## Notes

The hook is `on-add_aa-wikitags.py` since 1.1.0 (it was `on-add_wikitags.py`): `aa-` makes it run before the other hooks, so those that look at tags see these too. `tw -u wikitags` replaces the old file; installed by hand, delete the old one yourself.

(install notes can be found in the script comments.)

