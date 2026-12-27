---
title: SIP for Python
description: "SIP for Python: a sans-I/O protocol core and an asyncio user agent."
template: home.html
home:
  name: sipx
  buttons:
    - { label: Quickstart, href: quickstart/ }
    - { label: Command line, href: cli/ }
  picture:
    light: assets/images/bench.svg
    dark: assets/images/bench.svg
    alt: The sipx workbench with a call, its checks, the SIP ladder and a message
  highlights_title: What is in it
  highlights:
    - { icon: lucide/arrow-left-right, title: Client and server, text: "One AsyncUserAgent places and answers calls on one socket." }
    - { icon: lucide/package, title: No dependency, text: "The library needs only Python 3.14." }
    - { icon: lucide/lock, title: TLS, text: "Signalling over TLS, with the certificate always checked." }
    - { icon: lucide/terminal, title: Command line, text: "Register, call, answer and watch from the shell." }
    - { icon: lucide/flask-conical, title: SIP tests, text: "Write scenarios in Python and run them with sipx run." }
    - { icon: lucide/list-tree, title: Trace, text: "Every message with credentials masked, as text or as a ladder." }
  install:
    - { label: uv, command: uv add sipx }
    - { label: pip, command: pip install sipx }
---

One class, `AsyncUserAgent`, is both client and server on one socket. The `sipx`
command does the same from the shell.

sipx needs Python 3.14 and has no runtime dependency. It is experimental: the API
can still change.

## A short example

Two agents on the loopback address, one sending a message to the other. No server
needed.

```python
import asyncio

from sipx import AsyncUserAgent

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

## Guides

- [Registration](guides/registration.md)
- [Calls](guides/calls.md)
- [Incoming calls](guides/incoming.md)
- [Messages](guides/messages.md)
- [Presence](guides/presence.md)
- [Transfer](guides/transfer.md)
- [TLS](guides/tls.md)
- [Trace](guides/trace.md)

The command line is described in [The sipx command](cli/index.md).
