---
description: Ring, answer or reject calls, and read digits for a menu.
---

# Incoming calls

`@ua.on_call` receives each new call as an `IncomingCall`. The handler decides
what happens to it:

| Call                        | Sends                          |
| --------------------------- | ------------------------------ |
| `await call.ring()`         | `180 Ringing`                  |
| `await call.progress(sdp)`  | `183` with early media         |
| `call.answer(rtp)`          | `200 OK`, and gives the `Call` |
| `await call.reject()`       | `486`, or the status you give  |

!!! warning

    A handler that returns without answering gives the caller `480`. One that
    raises gives `500`.

## From the command line

`sipx answer` answers every call and lists them.

![sipx answer on a terminal: the address it registered, one call of 2 seconds that the caller ended and another in progress, each with the digits it heard](../assets/images/answer-screen.svg)

## Answer and echo

`bob` answers every caller but `carol` and sends the audio back.

```python
import asyncio

from sipx import AsyncUserAgent, IncomingCall, StatusError
from sipx.rtp import RtpSession

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:carol@127.0.0.1", local_address=LOCAL) as carol,
        AsyncUserAgent("sip:bob@127.0.0.1", local_address=LOCAL) as bob,
    ):

        @bob.on_call
        async def incoming(call: IncomingCall) -> None:
            if call.caller.uri.user == "carol":
                await call.reject()  # 486
                return
            await call.ring()
            async with RtpSession(LOCAL) as rtp, call.answer(rtp) as active:
                echo = bob.spawn(rtp.echo())
                await active.wait()  # until the caller hangs up
                echo.cancel()

        host, port = bob.transport.local_address
        uri = f"sip:bob@{host}:{port}"
        async with RtpSession(LOCAL) as rtp, alice.call(uri, rtp):
            await rtp.play(bytes(8000))
        try:
            async with RtpSession(LOCAL) as rtp, carol.call(uri, rtp):
                pass
        except StatusError as error:
            print("carol got", error.response.status_code)


asyncio.run(main())
```

```console
carol got 486
```

## A menu that reads digits

`receive_dtmf` raises `SipTimeoutError` when nothing is pressed and
`DialogError` when the caller hangs up.

```python
import asyncio

from sipx import (
    AsyncUserAgent,
    DialogError,
    IncomingCall,
    SipTimeoutError,
)
from sipx.rtp import RtpSession

LOCAL = ("127.0.0.1", 0)


async def main() -> None:
    async with (
        AsyncUserAgent("sip:alice@127.0.0.1", local_address=LOCAL) as alice,
        AsyncUserAgent("sip:ivr@127.0.0.1", local_address=LOCAL) as ivr,
    ):

        @ivr.on_call
        async def menu(call: IncomingCall) -> None:
            async with RtpSession(LOCAL) as rtp, call.answer(rtp) as active:
                await rtp.play(bytes(8000))  # your prompt
                try:
                    choice = await active.receive_dtmf(timeout=5)
                except SipTimeoutError:
                    choice = "0"
                except DialogError:
                    return
                print("choice:", choice)
                await active.bye()

        host, port = ivr.transport.local_address
        async with (
            RtpSession(LOCAL) as rtp,
            alice.call(f"sip:ivr@{host}:{port}", rtp) as call,
        ):
            await rtp.send_dtmf("2")
            await call.wait()  # the menu hangs up


asyncio.run(main())
```

```console
choice: 2
```

## Calls from a server

[Register](registration.md) first, then wait. The
[`answer.py` example](../examples.md#answer-calls) does both. Put the password in
`SIPX_PASSWORD`.

=== "Command line"

    ```bash
    sipx answer --aor sip:1002@pbx.example.com
    ```

=== "Python"

    ```bash
    SIPX_AOR=sip:1002@pbx.example.com uv run python examples/answer.py
    ```

Without `--aor`, `sipx answer` only listens, and you can call it directly:

```bash
sipx answer --port 5070
sipx call sip:test@127.0.0.1:5070   # in another terminal
```
