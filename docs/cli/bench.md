---
description: sipx bench, a full-screen editor to write, run and compare SIP tests.
---

# Workbench

`sipx bench` opens a folder in a full-screen editor. It needs the
[`tui` extra](../installation.md#live-screens) and a terminal.

```bash
sipx bench
sipx bench my-tests --env lab
```

![sipx bench after a run: the file tree, a scenario in the editor, the checks, the SIP ladder and the text of the message picked in it](../assets/images/bench.svg)

## The folder

```text
scenarios/   .py files with @scenario, as for sipx run
requests/    .sip files, as for sipx send
templates/   your own starts for new files
envs/        lab.toml, live.toml: the variables of each server
runs/        what each run sent and received
```

## Keys

| Key                | Does                                                              |
| ------------------ | ----------------------------------------------------------------- |
| `f5`               | saves and runs the open file; stops it when it is running         |
| `ctrl+n`           | new file from a template: calls, REGISTER, CANCEL, transfer       |
| `ctrl+s`           | saves                                                             |
| `ctrl+e`           | changes the environment                                           |
| `f6`               | in a request, answers a 401 or 407 or leaves it unanswered        |
| `ctrl+t`           | makes a scenario from the open request                            |
| `f2`               | goes to the earlier runs and back                                 |
| `r`, `d`, `x`, `/` | in the runs: run again, compare, export the messages, find        |
| `f3`, then `tab`   | goes to the ladder, then to the message, which up and down scroll |
| `c`                | in the ladder or the message, copies the whole message            |
| `ctrl+c`           | copies the text selected in the editor                            |
| `f4`               | turns the vi keys of the editor on and off; `--vi` starts on      |
| `ctrl+←`, `ctrl+→` | moves the divider beside the panel; the mouse drags it            |
| `ctrl+q`           | quits                                                             |

`ctrl+n` lists the templates:

![The New file menu of sipx bench, with templates for scenarios, requests and the environment](../assets/images/bench-new.svg)

## Details

- With the vi keys, `tab` goes to the next panel unless you are inserting text.
  `:w` saves, `:q` quits, `:wq` does both and `:q!` quits without saving.
- In the editor `ctrl+←` and `ctrl+→` move by a word. Move the divider from
  another panel or from the normal mode of vi.
- Text dragged over with the mouse is copied on release. In the vi editor, select
  with `v`, then `ctrl+c`. The terminal must accept the copy (OSC 52).
- Below 110 columns the message has no panel: `enter` in the ladder opens it.
- With one file in `envs/`, that is the environment; with more, `--env` or
  `ctrl+e` picks it.
- A failed run shows what changed since the last time the same scenario passed.
- Stopping a scenario, or quitting, first gives it 5 seconds to end its call.

The runs page (`f2`) shows why a run failed and which messages changed:

![The runs page of sipx bench: a failed run with its error, the changes since the last pass, where 486 Busy Here replaced 180, 200, ACK, BYE and 200, and the ladder](../assets/images/bench-failed.svg)

`d` compares every message of that run with the last one that passed:

![The comparison of two runs, line by line, down to where 486 Busy Here replaces 180 Ringing](../assets/images/bench-compare.svg)

## Passwords and runs

The password comes from `SIPX_PASSWORD`, is never written, and is used in a
request only after `f6`, until the environment changes.

`runs/` masks the credentials of the messages and keeps the rest, such as
addresses, numbers and variables in other headers. It has a `.gitignore` of its
own, so Git leaves it out.
