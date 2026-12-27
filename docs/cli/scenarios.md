---
description: Write SIP tests in Python and run them with sipx run.
---

# Scenarios

A scenario is an `async def` marked with `@scenario`. It gets an open agent and
the variables of the run. It passes when it returns and fails when it raises.

## Write one

```python title="scenarios/ivr.py"
from sipx.bench import scenario
from sipx.rtp import RtpSession


@scenario
async def call_ivr(ua, env):
    """The IVR answers and hears the digits."""
    async with RtpSession() as rtp, ua.call(env.ivr, rtp) as call:
        await rtp.send_dtmf("4")
        await rtp.send_dtmf("2")
    assert call.report.status_code == 200
    assert call.report.setup_seconds < 2
```

```toml title="envs/lab.toml"
aor = "sip:1001@pbx.example.com"
ivr = "sip:700@pbx.example.com"
```

## Run

```bash
sipx run scenarios/ --env lab
sipx run scenarios/ivr.py --env lab --var ivr=sip:701@pbx.example.com
sipx run scenarios/ --env lab --json
```

A failure shows the line, the values it compared and the file with its messages.
Here the second scenario expects the other side to hang up:

![Output of sipx run with two scenarios: call_ivr passed; menu_hangs_up failed, with the line scenarios/ivr.py:20, the assert, the value call.report.ended_by = 'local' and the trace file](../assets/images/run-screen.svg)

## Rules

- `run` takes a file or a folder. Files whose name starts with `_` are not run:
  the others import them.
- `env.name` is text, from `--var` or from the env file.
- `aor`, `user`, `proxy`, `transport`, `tls_ca`, `tls_cert` and `tls_key` in the
  env file set up the agent, unless the option is given.
- Scenarios run one after the other, each with a new agent. The agent is not
  registered: use `async with ua.register():` when the test needs it.
- One that takes longer than `--timeout` seconds (default 30) fails.
- An `assert` that fails in a handler or in `ua.spawn()` also fails the scenario.
- A failure leaves its messages in `runs/`, with credentials masked.
- The exit code is 0 when all pass and 1 when any fails.
- `--json` prints one line of JSON for each message, with the addresses of both
  sides, and for each result. It leaves nothing in `runs/`.

!!! warning

    Never put the password in the env file. It comes from `SIPX_PASSWORD`.

## Without a server

[`examples/scenarios/calls.py`](../examples.md#scenarios) starts its own server
on `127.0.0.1`:

```bash
sipx run examples/scenarios
```
