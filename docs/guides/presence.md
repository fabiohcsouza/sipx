---
description: Subscribe to presence or a busy lamp field, answer subscriptions and publish state.
---

# Presence and BLF

The event is `presence`, or `dialog` for a busy lamp field (BLF).

## Watch extensions

=== "Command line"

    ```bash
    sipx watch 1001 1002 --aor sip:1003@pbx.example.com
    ```

    `watch` shows who is in a call, by the `dialog` event. A bare name is at the
    domain of `--aor`.

=== "Python"

    ```python
    import asyncio

    from sipx import AsyncUserAgent
    from sipx.core.ext.dialoginfo import parse_dialog_info


    async def main() -> None:
        async with (
            AsyncUserAgent("sip:1001@pbx.example.com") as ua,
            ua.subscribe("sip:1002@pbx.example.com", "dialog") as subscription,
        ):
            notify = await subscription.receive(timeout=10)
            if notify is not None:
                print([d.state for d in parse_dialog_info(notify.body).dialogs])


    asyncio.run(main())
    ```

`subscribe` refreshes while the block runs, and each item is a NOTIFY request.
`receive` returns `None` once the subscription has ended, and raises
`SipTimeoutError` when nothing arrives in time. `async for notify in
subscription` reads them until the end.

`sipx.core.ext.dialoginfo` parses a `dialog` body, and
`sipx.core.ext.presence` a `presence` one.

![sipx watch on a terminal: extension 1001 free, 1002 in a call and 1003 ringing, with who calls and since when](../assets/images/watch-screen.svg)

## Answer a subscription

A handler accepts the SUBSCRIBE and `ua.notify` sends the state. Spawn the first
NOTIFY from the handler: the subscription exists once it has returned.

```python
import asyncio

from sipx import AsyncUserAgent, Request
from sipx.core.ext.presence import Presence, PresenceTuple, parse_pidf

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
    ):

        @bob.on("SUBSCRIBE")
        async def subscribed(request: Request) -> None:
            state = Presence("sip:bob@example.com", (PresenceTuple("t1", "open"),))
            bob.spawn(bob.notify(request, state.to_xml()))

        host, port = bob.transport.local_address
        async with alice.subscribe(f"sip:bob@{host}:{port}", "presence") as watched:
            notify = await watched.receive(timeout=5)
            print([t.basic for t in parse_pidf(notify.body).tuples])


asyncio.run(main())
```

```console
['open']
```

## Publish your state

The server has to accept PUBLISH. The publication is refreshed while the block
runs and removed when it ends; `publication.update(body)` changes the state.

```python
import asyncio

from sipx import AsyncUserAgent
from sipx.core.ext.presence import Presence, PresenceTuple


async def main() -> None:
    aor = "sip:1001@pbx.example.com"
    body = Presence(aor, (PresenceTuple("t1", "open"),)).to_xml()
    async with AsyncUserAgent(aor) as ua, ua.publish(aor, body) as publication:
        print("published, expires in", publication.expires, "s")


asyncio.run(main())
```

A server that asks for a password needs `auth=("1001", password)` on the agent,
as in [Registration](registration.md).
