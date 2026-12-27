---
description: Place a call, send audio and DTMF, hold it and read the report.
---

# Outgoing calls

## Place a call

=== "Command line"

    ```bash
    sipx call sip:600@pbx.example.com --aor sip:1001@pbx.example.com --dtmf 12 --duration 5
    ```

=== "Python"

    ```python
    import asyncio
    import os

    from sipx import AsyncUserAgent, SipError, StatusError
    from sipx.rtp import RtpSession


    async def main() -> None:
        auth = ("1001", os.environ["SIPX_PASSWORD"])
        async with AsyncUserAgent("sip:1001@pbx.example.com", auth=auth) as ua:
            try:
                async with (
                    asyncio.timeout(30),  # limits ringing and talking
                    RtpSession() as rtp,
                    ua.call("sip:600@pbx.example.com", rtp) as call,
                ):
                    await rtp.play(bytes(16000))  # one second of silence
                    for digit in "12#":
                        await rtp.send_dtmf(digit)
            except StatusError as error:
                print("refused:", error.response.status_code, error.response.reason)
            except (SipError, TimeoutError) as error:
                print("failed:", error)
            else:
                print(f"{call.report.duration:.1f} s, ended by {call.report.ended_by}")


    asyncio.run(main())
    ```

Leaving the `async with` block sends BYE. Cancelling a call that has not been
answered sends CANCEL.

![sipx call on a terminal: the call state, codec, lost packets, jitter, audio levels, the digits sent and the keys](../assets/images/call-screen.svg)

With the [`tui` extra](../installation.md#live-screens) the command shows this
screen: keys send digits, hold, open the [SIP ladder](trace.md) and hang up.

## Limit only the ringing

Put the timeout around `await ua.call(...)`, then use the call as a block.

```python
import asyncio

from sipx import AsyncUserAgent
from sipx.rtp import RtpSession


async def main() -> None:
    async with (
        AsyncUserAgent("sip:1001@pbx.example.com") as ua,
        RtpSession() as rtp,
    ):
        async with asyncio.timeout(30):
            call = await ua.call("sip:600@pbx.example.com", rtp)
        async with call:
            await call.hold()
            await asyncio.sleep(1)
            await call.resume()
        print(call.report.status_code, call.report.reason)


asyncio.run(main())
```

## Audio

PCM is 8 kHz, 16-bit, mono, as `bytes`: 16000 bytes are one second. The codecs
are PCMU and PCMA.

| Call                     | What it does                                                    |
| ------------------------ | --------------------------------------------------------------- |
| `rtp.play(pcm)`          | sends PCM at real-time pace                                     |
| `rtp.audio(seconds)`     | `async for` over the frames; `frame.concealed` is a lost packet |
| `rtp.send_dtmf(digit)`   | a digit in the audio stream (RFC 4733)                          |
| `call.send_dtmf(digit)`  | a digit as SIP INFO                                             |
| `call.receive_dtmf()`    | the next digit, from the audio or from INFO                     |

!!! warning

    Most servers expect `rtp.send_dtmf`. Use `call.send_dtmf` only when the
    server asks for INFO.

## Call report

`call.report`, also returned by `await call.wait()`, holds `status_code`,
`reason`, `setup_seconds`, `duration`, `ended_by` and `end_reason`. A refused
call raises `StatusError`, which carries `.response` and `.report`.
