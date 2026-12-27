---
title: SIP for Python
description: "SIP for Python: a sans-I/O protocol core and an asyncio user agent."
template: home.html
home:
  name: sipx
  buttons:
    - { label: Get started, href: getting-started/, icon: lucide/rocket }
    - { label: API, href: api/, icon: lucide/code }
    - { label: GitHub, href: "https://github.com/fabiohcsouza/sipx", icon: fontawesome/brands/github }
  code: true
  highlights_title: Highlights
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

```python
import asyncio

from sipx import AsyncUserAgent
from sipx.rtp import RtpSession


async def main() -> None:
    async with (
        AsyncUserAgent("sip:1001@pbx.example.com") as ua,
        RtpSession() as rtp,
        ua.call("sip:600@pbx.example.com", rtp),
    ):
        await rtp.send_dtmf("1")


asyncio.run(main())
```

One class, `AsyncUserAgent`, is both client and server on one socket. The `sipx`
command does the same from the shell.

sipx needs Python 3.14 and has no runtime dependency. It is experimental: the API
can still change.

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
