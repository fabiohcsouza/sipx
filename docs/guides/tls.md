---
description: Encrypt SIP signalling with TLS, trust a private authority and accept connections.
---

# TLS

!!! warning

    TLS covers the SIP signalling. The audio is still plain RTP, and SRTP is not
    supported.

## Connect to a server

=== "Command line"

    ```bash
    sipx register --aor sip:1001@pbx.example.com --transport tls
    sipx call sips:600@pbx.example.com --aor sip:1001@pbx.example.com --transport tls
    ```

=== "Python"

    ```python
    import asyncio
    import os

    from sipx import AsyncUserAgent


    async def main() -> None:
        auth = ("1001", os.environ["SIPX_PASSWORD"])
        aor = "sip:1001@pbx.example.com"
        async with AsyncUserAgent(aor, auth=auth, transport="tls") as ua:
            async with ua.register(keepalive=25) as registration:
                print(f"registered, expires in {registration.expires} s")


    asyncio.run(main())
    ```

The port is 5061 unless the URI has one. `sips:` URIs need `transport="tls"`.

The server certificate must be valid for the host in the URI and come from an
authority the system trusts. For a private authority name its PEM file, with
`tls_ca="ca.crt"` or `--tls-ca ca.crt`. The check cannot be turned off.
A PBX often puts an IP address in its `Contact`, which the certificate rarely
holds: requests to it go over the connection already verified.

## Calls over TLS

Calls come in over the connection to the registrar: `register(keepalive=25)`
keeps it open and registers again if it is lost. To accept connections as well,
give a certificate and an address:
`tls_cert="host.crt", tls_key="host.key", local_address=("0.0.0.0", 5061)`.

## Try it on one machine

Make a certificate for `localhost`:

```bash title="certificate"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 30 -subj /CN=localhost -addext subjectAltName=DNS:localhost -keyout host.key -out host.crt
```

`bob` accepts TLS with it, and `alice` trusts it:

```python
import asyncio

from sipx import AsyncUserAgent, Request


async def main() -> None:
    async with (
        AsyncUserAgent(
            "sip:bob@localhost",
            transport="tls",
            tls_cert="host.crt",
            tls_key="host.key",
            local_address=("127.0.0.1", 0),
        ) as bob,
        AsyncUserAgent(
            "sip:alice@localhost", transport="tls", tls_ca="host.crt"
        ) as alice,
    ):

        @bob.on("MESSAGE")
        async def received(request: Request) -> int:
            print(request.text())
            return 200

        port = bob.transport.local_address[1]
        response = await alice.message(f"sips:bob@localhost:{port}", "over TLS")
        print(response.status_code, response.reason)


asyncio.run(main())
```

```console
over TLS
200 OK
```

A certificate refused because the name or the authority is wrong raises
`TransportError`.
