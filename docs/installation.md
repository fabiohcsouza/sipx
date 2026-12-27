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

Next: the [quick start](quickstart.md).
