---
description: The sipx command, its subcommands, options and exit codes.
---

# Command line

Install the [`tui` extra](../installation.md#live-screens) for live screens.

## Commands

```text
sipx register [uri] [--expires 3600]
sipx options uri
sipx message uri text
sipx call uri [--dtmf DIGITS] [--duration S] [--play WAV] [--ladder | --json]
sipx answer [--port PORT] [--ring 1] [--play WAV]
sipx watch uri [uri ...]
sipx run path [--env NAME] [--var NAME=VALUE] [--timeout 30] [--json]
sipx send file [--to URI] [--env NAME] [--var NAME=VALUE] [--auth] [--json]
sipx bench [folder] [--env NAME] [--vi]
```

`sipx <command> --help` lists every option.

```bash
export SIPX_PASSWORD=...   # never on the command line
sipx register --aor sip:1001@pbx.example.com
sipx options sip:pbx.example.com --aor sip:1001@pbx.example.com
sipx message sip:1002@pbx.example.com "hello" --aor sip:1001@pbx.example.com
sipx call sip:600@pbx.example.com --aor sip:1001@pbx.example.com --dtmf 12 --ladder
sipx call sip:600@pbx.example.com --aor sip:1001@pbx.example.com --json
sipx answer --aor sip:1002@pbx.example.com
sipx watch 1001 1002 --aor sip:1003@pbx.example.com
```

## Options

| Option                    | Commands                | What it does                                 |
| ------------------------- | ----------------------- | -------------------------------------------- |
| `--aor`                   | all but `bench`         | this side's address, `sip:user@domain`       |
| `--user`                  | all but `bench`         | auth username, when not the user of `--aor`  |
| `--transport udp/tcp/tls` | all but `bench`         | default `udp`                                |
| `--proxy`                 | all but `send`, `bench` | SIP URI every request is sent to             |
| `--trace`                 | all but `send`, `bench` | prints the messages to stderr                |
| `--tls-ca`                | all but `bench`         | authorities to trust, in place of the system |
| `--tls-cert`, `--tls-key` | all but `send`, `bench` | this side's certificate and key              |

The password comes from `SIPX_PASSWORD`. When it is unset, `register`,
`answer --aor` and `--user` ask for it.

## Calls

- In plain output `call` hangs up after 10 seconds, or after `--duration`. On the
  live screen it stays until `q`.
- `--dtmf` sends the digits once the call is answered. A comma waits 2 seconds,
  for a menu that speaks before it listens: `--dtmf ",42#"`.
- `--play` takes a WAV file of 8 kHz, 16-bit, mono.
- `--json` prints the result for a script.
- `answer` registers when `--aor` is given and otherwise only listens.
  `answer` and `watch` run until Ctrl-C.

The output is plain text in a pipe, with `--json` or `--trace`, or without the
extra.

## Output

Plain output of each command, here against a server on `127.0.0.1`.

```console
$ sipx register --aor sip:1001@127.0.0.1:5080
registered, expires in 3600 s
$ sipx options sip:127.0.0.1:5080 --aor sip:1001@127.0.0.1:5080
200 OK
$ sipx message sip:1002@127.0.0.1:5080 hello --aor sip:1001@127.0.0.1:5080
200 OK
```

`send` shows what it sent and what came back, here with the file
[below](#send-a-message-from-a-file):

```console
$ sipx send options.sip --var user=1002 --to sip:127.0.0.1:5080
→ udp 127.0.0.1:5080
OPTIONS sip:1002@127.0.0.1 SIP/2.0
Via: SIP/2.0/UDP 127.0.0.1:53549;branch=z9hG4bK-118463fc0685b961efb43442;rport
Max-Forwards: 70
From: <sip:me@127.0.0.1:53549>;tag=979e477a35979aa2
To: <sip:1002@127.0.0.1>
Call-ID: 8c014cb5c6459bb137b0ddcbbdce400e
CSeq: 1 OPTIONS
Content-Length: 0

← 1 ms
SIP/2.0 200 OK
Via: SIP/2.0/UDP 127.0.0.1:53549;branch=z9hG4bK-118463fc0685b961efb43442;received=127.0.0.1;rport=53549
From: <sip:me@127.0.0.1:53549>;tag=979e477a35979aa2
To: <sip:1002@127.0.0.1>;tag=7b7486a3fc63acb5
Call-ID: 8c014cb5c6459bb137b0ddcbbdce400e
CSeq: 1 OPTIONS
Allow: ACK, BYE, CANCEL, INVITE, MESSAGE, OPTIONS, PRACK, REFER, REGISTER, UPDATE
Content-Length: 0
```

```console
$ sipx call sip:600@127.0.0.1:5080 --aor sip:1001@127.0.0.1:5080 --duration 2 --json
{
  "status_code": 200,
  "reason": "OK",
  "setup_seconds": 0.011,
  "duration": 2.004,
  "ended_by": "local",
  "end_reason": "BYE",
  "codec": "PCMU",
  "sent": 99,
  "received": 99,
  "lost": 0,
  "jitter_ms": 0.5
}
```

## Exit codes

| Code | When                                 |
| ---- | ------------------------------------ |
| 0    | success                              |
| 1    | the call, request or scenario failed |
| 2    | wrong arguments                      |
| 130  | Ctrl-C in plain text                 |

## Send a message from a file

`send` sends a file exactly as written, right or wrong, and prints the answers.
It sends nothing else: no ACK and no CANCEL.

```text title="options.sip"
OPTIONS sip:{{user}}@127.0.0.1 SIP/2.0
Via: SIP/2.0/{{transport}} {{local}};branch={{branch}};rport
Max-Forwards: 70
From: <sip:me@{{local}}>;tag={{tag}}
To: <sip:{{user}}@127.0.0.1>
Call-ID: {{call_id}}
CSeq: 1 OPTIONS
Content-Length: {{length}}
```

```bash
sipx send options.sip --var user=1002 --to sip:127.0.0.1:5060
```

`local`, `local_ip`, `transport`, `branch`, `tag`, `call_id` and `length` are
filled in for each run. Other names come from `--var` or from the TOML file of
`--env` (`--env lab` reads `envs/lab.toml`). `--auth` answers one `401` or `407`
with the password, as `--user` or the user of `--aor`.

## Tests

[Scenarios](scenarios.md) are SIP tests written in Python, and the
[workbench](bench.md) edits and runs them full screen.
