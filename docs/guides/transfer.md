---
description: Transfer a call with REFER, and accept a transfer from the other side.
---

# Call transfer

## Transfer a call

`call.refer(uri)` asks the other side to call `uri`. `transfer.wait()` returns
the final status of that new call, such as `200` or `486`.

The side being transferred has to accept it. `@call.on_refer` sets the handler,
and `refer.follow(rtp)` calls the target, reports the result and returns the new
`Call`. Without a handler the transfer is refused.

Here `alice` calls `bob`, then transfers `bob` to `carol`.

```python
import asyncio

from sipx import AsyncUserAgent, IncomingCall, IncomingRefer
from sipx.rtp import RtpSession

LOCAL = ("127.0.0.1", 0)


def address(ua: AsyncUserAgent, user: str) -> str:
    host, port = ua.transport.local_address
    return f"sip:{user}@{host}:{port}"


async def answer(call: IncomingCall) -> None:
    async with RtpSession(LOCAL) as rtp, call.answer(rtp) as active:

        @active.on_refer
        async def transferred(refer: IncomingRefer) -> None:
            async with RtpSession(LOCAL) as media, refer.follow(media):
                print("now talking to", refer.target.user)

        await active.wait()


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
        AsyncUserAgent("sip:carol@127.0.0.1", local_address=LOCAL) as carol,
    ):
        bob.on_call(answer)
        carol.on_call(answer)
        async with (
            RtpSession(LOCAL) as rtp,
            alice.call(address(bob, "bob"), rtp) as call,
        ):
            transfer = await call.refer(address(carol, "carol"))
            print("transfer result:", await transfer.wait(timeout=10))
            await asyncio.sleep(0.2)


asyncio.run(main())
```

```console
transfer result: 200
now talking to carol
```

```mermaid
sequenceDiagram
  participant A as sipx
  participant B as Peer
  participant C as Target
  Note over A,B: call established
  A->>B: REFER (Refer-To: Target)
  B-->>A: 202 Accepted
  B->>A: NOTIFY (100 Trying)
  A-->>B: 200 OK
  B->>C: INVITE
  C-->>B: 200 OK
  B->>C: ACK
  B->>A: NOTIFY (200 OK)
  A-->>B: 200 OK
  A->>B: BYE
  B-->>A: 200 OK
```

After the `202`, the `NOTIFY` requests report how the new call goes: first that
it is being tried, then its final status.

## Attended transfer

Talk to the target first, then replace that call with
`await call.refer("sip:700@pbx.example.com", replaces=consultation)`, where
`consultation` is the `Call` you already have with the target.

!!! note

    Some servers accept a transfer only of a bridged call. Asterisk does: a call
    to an echo or a tone extension cannot be transferred. See the
    [interop lab](../interop.md).

The [`transfer.py` example](../examples.md#transfer) does a blind transfer from
the command line.
