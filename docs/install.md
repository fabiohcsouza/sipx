---
description: Install sipx with uv or pip, with or without the live screens of the command line.
---

# Installation

sipx needs Python 3.14 or later and has no runtime dependency. It is an
experimental library: the API can still change between versions.

## The library and the command

=== "uv"

    ```bash
    uv add sipx
    ```

=== "pip"

    ```bash
    pip install sipx
    ```

Both install the `sipx` package and the `sipx` command.

## Live screens

The `tui` extra adds [tuitela](https://github.com/fabiohcsouza/tuitela). It gives
`call`, `answer`, `watch` and `run` a live screen, and it is required by
[`sipx bench`](cli/bench.md).

=== "uv"

    ```bash
    uv add "sipx[tui]"
    ```

=== "pip"

    ```bash
    pip install "sipx[tui]"
    ```

## Try it without installing

[`uvx`](https://docs.astral.sh/uv/guides/tools/) runs the `sipx` command from
PyPI without adding it to a project. These two need no server: the first
terminal answers, the second calls it.

```bash
uvx --python 3.14 sipx answer --port 5070
```

```bash
uvx --python 3.14 sipx call sip:test@127.0.0.1:5070 --dtmf 123 --duration 5 --ladder
```

With the [live screens](#live-screens), to dial, hold and open the SIP ladder:

```bash
uvx --python 3.14 --from "sipx[tui]" sipx call sip:test@127.0.0.1:5070
```

The [workbench](cli/bench.md), from a folder for your tests:

```bash
uvx --python 3.14 --from "sipx[tui]" sipx bench
```

## Check the install

=== "uv"

    ```bash
    uv run python -c "import sipx; print(sipx.__version__)"
    uv run sipx --help
    ```

=== "pip"

    ```bash
    python -c "import sipx; print(sipx.__version__)"
    sipx --help
    ```

Next: the [getting started](getting-started.md).
