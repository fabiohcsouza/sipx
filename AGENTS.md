# AGENTS.md

sipx is a SIP library for Python: a core with no I/O, an asyncio user agent, RTP
audio and the `sipx` command. It requires Python 3.14 or newer and has no
runtime dependencies.

## Layout

| Path             | What is in it                                        |
| ---------------- | ---------------------------------------------------- |
| `src/sipx/core/` | Messages, SDP, RTP, authentication, dialogs. No I/O  |
| `src/sipx/`      | The user agent, calls, registrations, settings       |
| `src/sipx/cli/`  | The `sipx` command                                   |
| `tests/`         | pytest                                               |
| `docs/`          | The pages of the site, configured in `zensical.toml` |
| `examples/`      | Programs that run against a server                   |
| `skills/sipx/`   | The skill that teaches an AI agent to use sipx       |
| `scripts/`       | `screens.py` draws the images of the site            |

## Commands

```bash
uv sync --all-groups
uv run task check    # lint, types, security and tests: what CI runs
uv run task format   # fixes what ruff and rumdl can fix
uv run task docs     # the site, in site/, with a strict build
```

## Rules

- `sipx.core` does no I/O. Sockets and timers live outside it.
- Add no runtime dependency.
- A warning fails the tests, so close sockets and await coroutines.
- Docstrings are Markdown: the API reference of the site is generated from them.
- A change in behavior updates `docs/`, `skills/sipx/` and `CHANGELOG.md` in the
  same pull request.
- `TODO.md` lists what is left.

## Branches and releases

- Work lands on `dev`. `master` changes through a pull request with checks green.
- A release is the next patch version in `pyproject.toml` and
  `sipx.__version__`, the version named in `skills/sipx/SKILL.md`, an entry in
  `CHANGELOG.md` and a GitHub release on the tag `vX.Y.Z`, which publishes to
  PyPI.
