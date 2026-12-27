"""The code on the pages of ``docs/`` runs, and its command lines parse.

A page calls ``pbx.example.com``; here that name is an agent on this machine.
"""

import asyncio
import contextlib
import re
import shlex
import subprocess
import textwrap
import tomllib
from pathlib import Path

import pytest

from sipx import AsyncUserAgent, IncomingCall, IncomingRefer, Request, Response
from sipx.bench import Env, is_scenario
from sipx.cli import main
from sipx.cli.command import _parser
from sipx.core.ext.presence import Presence, PresenceTuple
from sipx.rtp import RtpSession

ROOT = Path(__file__).parents[1]
DOCS = ROOT / "docs"
SERVER = "pbx.example.com"
FENCE = re.compile(r"^( *)```(\w+)([^\n]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
BLOCKS = [
    (
        page.relative_to(DOCS).as_posix(),
        found[2],
        textwrap.dedent(found[4]),
        found.end(),
    )
    for page in sorted(DOCS.rglob("*.md"))
    for found in FENCE.finditer(page.read_text(encoding="utf-8"))
]
PYTHON = [
    pytest.param(page, code, end, id=f"{page}-{number}")
    for number, (page, language, code, end) in enumerate(BLOCKS)
    if language == "python" and not code.startswith("--8<--")
]
OPENSSL = next(c for _, _, c, _ in BLOCKS if c.startswith("openssl "))
DIALOG_INFO = (
    b'<?xml version="1.0"?><dialog-info xmlns="urn:ietf:params:xml:ns:dialog-info"'
    b' version="0" state="full" entity="sip:1002@example.com"/>'
)


@contextlib.asynccontextmanager
async def server(**options):
    """Takes what the pages send to their server."""
    options.setdefault("local_address", ("0.0.0.0", 0))
    async with AsyncUserAgent(**options) as ua:

        @ua.on("REGISTER")
        async def registrar(request: Request) -> int:
            return 200

        @ua.on("MESSAGE")
        async def message(request: Request) -> int:
            return 200

        @ua.on("PUBLISH")
        async def publish(request: Request) -> Response:
            headers = [("SIP-ETag", "e"), ("Expires", "600")]
            return Response.for_request(request, 200, headers=headers)

        @ua.on("SUBSCRIBE")
        async def subscribe(request: Request) -> None:
            body, kind = DIALOG_INFO, "application/dialog-info+xml"
            if request.headers.get("Event") == "presence":
                state = Presence("sip:a@example.com", (PresenceTuple("t", "open"),))
                body, kind = state.to_xml(), "application/pidf+xml"
            ua.spawn(ua.notify(request, body, content_type=kind))

        async def transferred(refer: IncomingRefer) -> None:
            await refer.notify(200)

        @ua.on_call
        async def incoming(call: IncomingCall) -> None:
            async with RtpSession(("127.0.0.1", 0)) as rtp:
                active = await call.answer(rtp)
                active.on_refer(transferred)
                await active.wait()

        yield ua.transport.local_address[1]


@pytest.fixture
def folder(tmp_path, monkeypatch) -> Path:
    """An empty folder with the certificate the TLS page makes."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SIPX_PASSWORD", "secret")
    subprocess.run(shlex.split(OPENSSL), check=True, capture_output=True)  # noqa: S603
    return tmp_path


@pytest.mark.parametrize(("page", "code", "end"), PYTHON)
async def test_block(
    page: str, code: str, end: int, folder, monkeypatch, capsys
) -> None:
    options, host = {}, "127.0.0.1"
    if 'transport="tls"' in code and SERVER in code:
        host = "localhost"
        monkeypatch.setenv("SSL_CERT_FILE", str(folder / "host.crt"))
        options = {"transport": "tls", "tls_cert": "host.crt", "tls_key": "host.key"}
        options["local_address"] = ("127.0.0.1", 0)
    async with server(**options) as port:
        address = f"{host}:{port}"
        source = code.replace(SERVER, address)
        scope: dict = {"__name__": "__main__"}
        compiled = compile(source, page, "exec")
        # In a thread: each block calls asyncio.run itself.
        await asyncio.to_thread(exec, compiled, scope)
        scenarios = [value for value in scope.values() if is_scenario(value)]
        for scenario in scenarios:
            env = Env({"ivr": f"sip:700@{address}"})
            async with AsyncUserAgent(f"sip:1001@{address}") as ua:
                await scenario(ua, env)
    # The output the page shows after the block is the one it gives.
    shown = re.match(
        r"\s*```console\n(.*?)```",
        (DOCS / page).read_text("utf-8")[end:],
        re.DOTALL,
    )
    if shown:
        lines = [x for x in shown[1].splitlines() if not x.startswith("$ ")]
        assert capsys.readouterr().out.splitlines() == lines


def test_the_message_file_is_answered(folder) -> None:
    (text,) = [c for _, _, c, _ in BLOCKS if c.startswith("OPTIONS sip:{{")]
    Path("options.sip").write_text(text, encoding="utf-8")

    async def send() -> int:
        async with server() as port:
            argv = ["send", "options.sip", "--var", "user=1002"]
            argv += ["--to", f"sip:127.0.0.1:{port}"]
            return await asyncio.to_thread(main, argv)

    assert asyncio.run(send()) == 0


def test_the_env_files_are_toml() -> None:
    found = [c for _, language, c, _ in BLOCKS if language == "toml"]
    assert found
    for text in found:
        assert tomllib.loads(text)


def test_the_commands_parse() -> None:
    line = re.compile(r"^(?:\$ )?(?:SIPX_\w+=\S+ )?(?:uv run )?sipx (.+)$", re.M)
    commands = [
        command
        for _, language, code, _ in BLOCKS
        if language in ("bash", "console")
        for command in line.findall(code.replace("\\\n", " "))
        if command != "--help"
    ]
    assert len(commands) > 20
    for command in commands:
        _parser().parse_args(shlex.split(command, comments=True))


def test_the_synopsis_has_real_options() -> None:
    (synopsis,) = [c for _, _, c, _ in BLOCKS if c.startswith("sipx register [uri]")]
    subcommands = _parser()._subparsers._group_actions[0].choices
    for row in synopsis.splitlines():
        options = subcommands[row.split()[1]]._option_string_actions
        assert set(re.findall(r"--[\w-]+", row)) <= set(options), row


def test_the_included_files_exist_and_every_example_is_shown() -> None:
    included = {
        path
        for page in DOCS.rglob("*.md")
        for path in re.findall(r'^--8<-- "(.+)"$', page.read_text("utf-8"), re.M)
    }
    assert all((ROOT / path).is_file() for path in included)
    scripts = {p.relative_to(ROOT).as_posix() for p in ROOT.glob("examples/**/*.py")}
    assert scripts <= included
