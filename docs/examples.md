---
description: The scripts of the examples folder and how to run each one.
---

# Examples

The scripts are in
[`examples/`](https://github.com/fabiohcsouza/sipx/tree/master/examples) of the
repository. Run them from a clone:

```bash
git clone https://github.com/fabiohcsouza/sipx
cd sipx
uv sync
```

`SIPX_AOR` is this side's address and `SIPX_PASSWORD` its password. Both are
optional where no server asks for them. The [interop lab](interop.md) runs an
Asterisk to try them against.

## Loopback call

Two agents on 127.0.0.1: audio, DTMF and the call report. No server.

```bash
uv run python examples/loopback.py
```

```python title="examples/loopback.py"
--8<-- "examples/loopback.py"
```

## Register

Registers, stays for some seconds and unregisters.

```bash
uv run python examples/register.py 30
```

```python title="examples/register.py"
--8<-- "examples/register.py"
```

## OPTIONS

Asks whether an address answers.

```bash
uv run python examples/options.py sip:600@pbx.example.com
```

```python title="examples/options.py"
--8<-- "examples/options.py"
```

## Place a call

Plays a tone or a WAV file, sends DTMF and prints the report.

```bash
uv run python examples/call.py sip:700@pbx.example.com --dtmf 42# --hold
```

```python title="examples/call.py"
--8<-- "examples/call.py"
```

## Answer calls

Answers and echoes the audio back. The default port is 5062.

```bash
uv run python examples/answer.py 5062
```

```python title="examples/answer.py"
--8<-- "examples/answer.py"
```

## Instant messages

Listens for messages, or sends one.

```bash
uv run python examples/message.py listen 5062
uv run python examples/message.py send sip:bob@127.0.0.1:5062 "hello"
```

```python title="examples/message.py"
--8<-- "examples/message.py"
```

## Presence and BLF

Watches `presence` or `dialog`, or publishes presence to a server that accepts PUBLISH.

```bash
uv run python examples/presence.py watch sip:1002@pbx.example.com dialog
uv run python examples/presence.py publish sip:1001@pbx.example.com open
```

```python title="examples/presence.py"
--8<-- "examples/presence.py"
```

## Transfer

Calls, then does a blind transfer.

```bash
uv run python examples/transfer.py sip:1002@pbx.example.com sip:700@pbx.example.com
```

```python title="examples/transfer.py"
--8<-- "examples/transfer.py"
```

## Trace

Prints the messages of an exchange, with credentials masked.

```bash
uv run python examples/trace.py sip:600@pbx.example.com
```

```python title="examples/trace.py"
--8<-- "examples/trace.py"
```

## Microphone and speaker

Talks on a call. It needs `sounddevice` and PortAudio, which sipx itself does not use.

```bash
uv run --with sounddevice python examples/soundcard.py sip:600@pbx.example.com
```

```python title="examples/soundcard.py"
--8<-- "examples/soundcard.py"
```

## Scenarios

Tests for [`sipx run`](cli/scenarios.md), with their own server on 127.0.0.1.

```bash
uv run sipx run examples/scenarios
```

```python title="examples/scenarios/calls.py"
--8<-- "examples/scenarios/calls.py"
```

## Shared helpers

The account from the environment and the test audio.

```python title="examples/_common.py"
--8<-- "examples/_common.py"
```
