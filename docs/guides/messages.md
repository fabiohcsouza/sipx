---
description: Send and receive SIP instant messages with MESSAGE.
---

# Messages

## Send

=== "Command line"

    ```bash
    sipx message sip:1002@pbx.example.com "hello" --aor sip:1001@pbx.example.com
    ```

=== "Python"

    ```python
    import asyncio
    import os

    from sipx import AsyncUserAgent


    async def main() -> None:
        auth = ("1001", os.environ["SIPX_PASSWORD"])
        async with AsyncUserAgent("sip:1001@pbx.example.com", auth=auth) as ua:
            response = await ua.message("sip:1002@pbx.example.com", "hello")
            print(response.status_code, response.reason)


    asyncio.run(main())
    ```

## Receive

`@ua.on("MESSAGE")` handles each one. Return a status code, a
`(status, reason)` pair, a `Response`, or `None` for `200`.

```python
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
            print(f"{request.from_address.uri.user}: {request.text()}")
            return 200

        host, port = bob.transport.local_address
        response = await alice.message(f"sip:bob@{host}:{port}", "lunch?")
        response.raise_for_status()


asyncio.run(main())
```

```console
alice: lunch?
```

!!! note

    `message` returns the response whatever its status. Check
    `response.is_success` or call `response.raise_for_status()`.

The same `on()` serves other methods, such as `INFO` or `SUBSCRIBE`. The
[`message.py` example](../examples.md#instant-messages) listens on a port and
sends from the command line.
