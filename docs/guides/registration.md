---
description: Register at a server, keep the binding alive and remove it.
---

# Registration

A server sends you calls only while your address is registered. `ua.register()`
registers, refreshes before it expires and removes the binding when the block
ends.

## Register

=== "Command line"

    ```bash
    export SIPX_PASSWORD=...   # never on the command line
    sipx register --aor sip:1001@pbx.example.com
    ```

    The command registers, prints the time granted and unregisters.

=== "Python"

    ```python
    import asyncio
    import os

    from sipx import AsyncUserAgent, Registration


    async def main() -> None:
        auth = ("1001", os.environ["SIPX_PASSWORD"])
        async with AsyncUserAgent("sip:1001@pbx.example.com", auth=auth) as ua:
            async with ua.register(keepalive=25) as registration:
                print(f"registered, expires in {registration.expires} s")

                @registration.on_change
                def refreshed(current: Registration) -> None:
                    print(current.error or "refreshed")

                await asyncio.sleep(5)  # stay as long as you need
        print("unregistered")


    asyncio.run(main())
    ```

The registrar is the domain of the address. Pass another one as
`ua.register("sip:registrar.example.com")`, and another lifetime as `expires=`.

```mermaid
sequenceDiagram
  participant A as sipx
  participant R as Registrar
  A->>R: REGISTER
  R-->>A: 401 Unauthorized (Digest challenge)
  A->>R: REGISTER with Authorization
  R-->>A: 200 OK
```

The first `REGISTER` carries no password; the `401` brings the Digest challenge
and the second one, sent with `Authorization`, answers it.

## Behind NAT

`keepalive=25` sends a CRLF ping every 25 seconds, which keeps the NAT binding
open. Over TCP and TLS it also keeps the connection the calls come in on, and
registers again if that connection is lost. With a fixed public address, pass
`public_address=(host, port)` to the agent.

## Errors

A refused registration raises `StatusError`, with the answer in
`error.response`. A refresh that fails later does not raise: it is stored in
`registration.error`, reported to `on_change` and tried again.

!!! warning

    Registering does not answer calls. Set an
    [`on_call` handler](incoming.md) before you wait for them, and keep the
    program running.
