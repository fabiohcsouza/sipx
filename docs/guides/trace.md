---
description: See every SIP message with credentials masked, as text or as a ladder.
---

# Trace and ladder

## From the command line

`--ladder` shows who sent what and when. `--trace` prints the messages to stderr.

```bash
sipx call sip:600@pbx.example.com --aor sip:1001@pbx.example.com --ladder
sipx options sip:pbx.example.com --aor sip:1001@pbx.example.com --trace
```

![The SIP ladder of a call above the text of the 200 OK picked in it, with its headers and SDP](../assets/images/sip-ladder.svg)

On the live screen of `call`, `l` opens the ladder. Up and down pick a message
and show its text, page up and page down scroll it, and the ladder stays after
the call until `q`, unless `--duration` is given.

## From Python

`redact()` gives a message as text with its credentials masked. Event hooks see
each message the agent sends or receives.

```python
import asyncio

from sipx import AsyncUserAgent, EventHooks, Request, Response, redact

LOCAL = ("127.0.0.1", 0)


def trace(message: Request | Response) -> None:
    print(redact(message))


async def main() -> None:
    hooks: EventHooks = {
        "request": [trace],
        "provisional": [trace],
        "response": [trace],
        "incoming_request": [trace],
        "outgoing_response": [trace],
    }
    async with (
        AsyncUserAgent(local_address=LOCAL, event_hooks=hooks) as alice,
        AsyncUserAgent(local_address=LOCAL) as bob,
    ):
        host, port = bob.transport.local_address
        await alice.options(f"sip:bob@{host}:{port}")


asyncio.run(main())
```

!!! warning

    Print messages through `redact()`, not `to_bytes()`. It masks the
    credentials and keeps the rest: addresses, numbers and SDP.

## When a call fails

| What you see                    | Look at                                                               |
| ------------------------------- | --------------------------------------------------------------------- |
| `401` or `407` in the end       | the password, or an auth username other than the user of the address  |
| `403` or `404`                  | the account or the dialled number at the server                       |
| `488`                           | no codec in common: the server must allow PCMU or PCMA                |
| `SipTimeoutError`               | address, port, transport or firewall; try `sipx options`              |
| `certificate of X refused`      | the host in the URI is not in the certificate, or `tls_ca` is missing |
| connected, no audio             | `rtp.sent_packets`, `rtp.stats.received`, NAT and the server's media  |
| `sips:` needs the tls transport | `transport="tls"`                                                     |
