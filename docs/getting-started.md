---
description: Send a message and place a call between two agents on one machine, then talk to a server.
---

# Quick start

Everything in sipx goes through one class, `AsyncUserAgent`. It is both client
and server on one socket, and it is opened with `async with`.

## Two agents, no server

`alice` sends a message to `bob`. Both listen on the loopback address; port `0`
picks a free port, so the URI to call takes it from the transport.

```python title="hello.py"
import asyncio

from sipx import AsyncUserAgent, Request

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
    ):

        @bob.on("MESSAGE")
        async def received(request: Request) -> int:
            print(request.text())
            return 200

        host, port = bob.transport.local_address  # (1)!
        response = await alice.message(f"sip:bob@{host}:{port}", "hello")
        print(response.status_code, response.reason)


asyncio.run(main())
```

1. Port 0 in `LOCAL` takes a free port; this is the one Bob got.

```console
$ python hello.py
hello
200 OK
```

## A call with a digit

The same two agents, now with a call. `RtpSession` carries the audio, so it opens
before the call: the offer needs its port.

```python title="call.py"
import asyncio

from sipx import AsyncUserAgent, IncomingCall
from sipx.rtp import RtpSession

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
    ):

        @bob.on_call
        async def incoming(call: IncomingCall) -> None:
            async with RtpSession(LOCAL) as rtp, call.answer(rtp) as active:
                print("bob heard", await active.receive_dtmf(timeout=5))
                await active.wait()  # until alice hangs up

        host, port = bob.transport.local_address
        async with (
            RtpSession(LOCAL) as rtp,
            alice.call(f"sip:bob@{host}:{port}", rtp) as call,
        ):
            await rtp.send_dtmf("5")
            await asyncio.sleep(0.2)

        print(call.report.status_code, "ended by", call.report.ended_by)


asyncio.run(main())
```

```console
$ python call.py
bob heard 5
200 ended by local
```

## Against a server

Put the password in `SIPX_PASSWORD`. These send OPTIONS, which tells whether the
server answers.

=== "Command line"

    ```bash
    sipx options sip:pbx.example.com --aor sip:1001@pbx.example.com
    ```

=== "Python"

    ```python
    import asyncio
    import os

    from sipx import AsyncUserAgent


    async def main() -> None:
        auth = ("1001", os.environ["SIPX_PASSWORD"])
        async with AsyncUserAgent("sip:1001@pbx.example.com", auth=auth) as ua:
            response = await ua.options("sip:pbx.example.com")
            print(response.status_code, response.reason)


    asyncio.run(main())
    ```

`options`, `message` and `request` return the response whatever its status.
`call`, `register`, `subscribe`, `publish` and `refer` raise `StatusError` when
refused.

## Next

- [Register](guides/registration.md) so calls reach you.
- [Place calls](guides/calls.md) and [answer them](guides/incoming.md).
- [API reference](api/index.md) and [examples](examples.md).
