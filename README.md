# sipx

[![lint](https://img.shields.io/github/actions/workflow/status/fabiohcsouza/sipx/lint.yml?branch=master&label=lint)](https://github.com/fabiohcsouza/sipx/actions/workflows/lint.yml)
[![test](https://img.shields.io/github/actions/workflow/status/fabiohcsouza/sipx/test.yml?branch=master&label=test)](https://github.com/fabiohcsouza/sipx/actions/workflows/test.yml)
[![release](https://img.shields.io/github/v/release/fabiohcsouza/sipx)](https://github.com/fabiohcsouza/sipx/releases/latest)
[![PyPI](https://img.shields.io/pypi/v/sipx)](https://pypi.org/project/sipx/)
[![Python](https://img.shields.io/pypi/pyversions/sipx)](https://pypi.org/project/sipx/)
[![PyPI downloads](https://img.shields.io/pypi/dm/sipx)](https://pypistats.org/packages/sipx)
[![license](https://img.shields.io/github/license/fabiohcsouza/sipx)](https://github.com/fabiohcsouza/sipx/blob/master/LICENSE)

SIP for Python: a sans-I/O protocol core and an asyncio user agent. One class,
`AsyncUserAgent`, is both client and server on one socket. It needs Python 3.14
and has no runtime dependency.

It is an experimental library: the API can still change.

Documentation: <https://fabiohcsouza.github.io/sipx/>

## Install

```bash
pip install sipx    # or: uv add sipx
```

## Quick start

Two agents on the loopback address, one calling the other. No server needed.

```python
import asyncio

from sipx import AsyncUserAgent, IncomingCall

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
    ):

        @bob.on("MESSAGE")
        async def received(request) -> int:
            print(request.text())
            return 200

        host, port = bob.transport.local_address
        response = await alice.message(f"sip:bob@{host}:{port}", "hello")
        print(response.status_code, response.reason)


asyncio.run(main())
```

[`examples/loopback.py`](examples/loopback.py) does the same with a call, RTP
audio and DTMF.

![The live screen of `sipx call`: call state, codec, packet loss, jitter, audio levels and keys](https://fabiohcsouza.github.io/sipx/assets/images/call-screen.svg)

The guides, the command line and the API reference are on the
[documentation site](https://fabiohcsouza.github.io/sipx/).

## What is in this version

In: REGISTER with Digest; INVITE, ACK, BYE, CANCEL; dialogs and transactions;
SDP offer/answer; RTP with G.711, RTCP, DTMF (RFC 4733 and INFO); UDP, TCP and
TLS; OPTIONS, MESSAGE, INFO; hold and resume; PRACK; session timers;
SUBSCRIBE/NOTIFY, presence, BLF, PUBLISH; REFER and Replaces; identity headers;
`rport` and keep-alive; a redacted SIP trace and a call report.

Not in this version: WebSocket, ICE/STUN/TURN, SRTP, DNS NAPTR/SRV, MWI,
GRUU and outbound, Opus, a blocking API.

The RFC by RFC list is in [`docs/rfc-compliance.md`](docs/rfc-compliance.md).

## Skill for AI agents

[`skills/sipx/`](skills/sipx/SKILL.md) is an [Agent Skill](https://agentskills.io):
it teaches an agent such as Claude Code to use the library and the command, with
the API, how to test without a server and what to look at when a call fails.

```bash
npx skills add fabiohcsouza/sipx        # this project
npx skills add fabiohcsouza/sipx -g     # every project of your user
```

Without Node, copy `skills/sipx/` to `~/.claude/skills/`, or to
`.claude/skills/` in one project.

## Development

```bash
uv sync --all-groups
uv run task check
uv run task docs    # the documentation site, in site/
uv run python scripts/screens.py    # draws the images of the site again
```

- [Changelog](CHANGELOG.md)
- License: [MIT](LICENSE)
