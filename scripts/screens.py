"""Draws the images of the documentation from real exchanges on 127.0.0.1."""

from __future__ import annotations

import asyncio
import contextlib
import html
import math
import re
import tempfile
import threading
from pathlib import Path

from tuitela import Col
from tuitela.render.export import CELL_W, save_frame
from tuitela.render.node import render

from sipx import (
    AsyncUserAgent,
    IncomingCall,
    IncomingRefer,
    Request,
    Response,
    SipError,
    StatusError,
    TransportError,
    routing,
)
from sipx.cli import command, live
from sipx.cli.answer import AnswerJob
from sipx.cli.bench import runs
from sipx.cli.bench.app import app as bench_app
from sipx.cli.call import CallJob
from sipx.cli.ladder import Ladder
from sipx.cli.run import RunJob
from sipx.cli.watch import WatchJob
from sipx.rtp import RtpSession

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "images"
MARGIN = 12  # the site rounds the corners of a picture
LOCAL = ("127.0.0.1", 0)
SERVER = "127.0.0.1:5080"
ANSWERING = 5090  # the port of the `sipx answer` screen
TONE = (int(6000 * math.sin(n * 0.35)) for n in range(240_000))  # 30 seconds
AUDIO = b"".join(sample.to_bytes(2, "little", signed=True) for sample in TONE)
# Listening on 0.0.0.0, an agent names this machine's network address in Contact
# and SDP. No picture may show it, here or in the processes the workbench starts.
LOOPBACK = "import sipx.routing as r; r.route_source = lambda host: '127.0.0.1'; "

SCENARIO = """from sipx.bench import scenario
from sipx.rtp import RtpSession


@scenario
async def call_ivr(ua, env):
    \"\"\"The menu answers and hears a digit.\"\"\"
    async with RtpSession() as rtp:
        async with ua.call(env.ivr, rtp) as call:
            await rtp.send_dtmf("4")
    assert call.report.status_code == 200
"""
FAILING = """

@scenario
async def menu_hangs_up(ua, env):
    \"\"\"The menu ends the call after the digit.\"\"\"
    async with RtpSession() as rtp:
        async with ua.call(env.ivr, rtp) as call:
            await rtp.send_dtmf("9")
    assert call.report.ended_by == "remote"
"""


class Peer:
    """The server every picture talks to, in a thread of its own."""

    def __init__(self) -> None:
        self.busy = False
        self.ready = threading.Event()
        self.loop: asyncio.AbstractEventLoop
        threading.Thread(target=asyncio.run, args=[self.serve()], daemon=True).start()
        self.ready.wait(5)

    async def serve(self) -> None:
        self.loop = asyncio.get_running_loop()
        self.loop.set_exception_handler(quiet)
        host, port = SERVER.split(":")
        async with AsyncUserAgent(local_address=(host, int(port))) as ua:
            ua.on("REGISTER")(self.registrar)
            ua.on_call(self.answer)

            @ua.on("SUBSCRIBE")
            async def subscribe(request: Request) -> None:
                ua.spawn(notify(ua, request))

            self.ready.set()
            await asyncio.Event().wait()

    async def registrar(self, request: Request) -> Response:
        headers = request.headers
        if "sip:alice@" in headers["To"] and "Authorization" not in headers:
            digest = 'Digest realm="example.com", nonce="4f1c9a", qop="auth"'
            challenge = [("WWW-Authenticate", digest)]
            return Response.for_request(request, 401, headers=challenge)
        kept = [("Contact", request.headers["Contact"]), ("Expires", "3600")]
        return Response.for_request(request, 200, headers=kept)

    async def answer(self, call: IncomingCall) -> None:
        if self.busy:
            await call.reject(486)
            return
        await call.ring()
        if call.request.uri.user == "1003":
            await call.wait_cancelled()
            return
        await asyncio.sleep(0.4)
        async with RtpSession(LOCAL) as rtp, call.answer(rtp) as active:
            active.on_refer(transferred)
            echo = asyncio.create_task(rtp.echo(raw=True))
            await active.wait()
            echo.cancel()


def quiet(loop: asyncio.AbstractEventLoop, context: dict) -> None:
    """A screen that closed before its answer arrived is not news."""
    if not isinstance(context.get("exception"), TransportError):
        loop.default_exception_handler(context)


async def notify(ua: AsyncUserAgent, request: Request) -> None:
    body, kind = dialogs(request.uri.user), "application/dialog-info+xml"
    with contextlib.suppress(SipError):  # the watcher may have left already
        await ua.notify(request, body, content_type=kind)


async def transferred(refer: IncomingRefer) -> None:
    async with RtpSession(LOCAL) as media, refer.follow(media) as new:
        await new.wait()


def dialogs(user: str | None) -> bytes:
    """What `sipx watch` is told: 1002 is in a call, 1003 rings."""
    state = {"1002": "confirmed", "1003": "early"}.get(user or "")
    entry = ""
    if state:
        entry = (
            f'<dialog id="a" direction="recipient"><state>{state}</state>'
            "<remote><identity>sip:1004@example.com</identity></remote></dialog>"
        )
    return (
        '<?xml version="1.0"?><dialog-info version="0" state="full" '
        'xmlns="urn:ietf:params:xml:ns:dialog-info" '
        f'entity="sip:{user}@example.com">{entry}</dialog-info>'
    ).encode()


def draw(name: str, lines: list, width: int = 80) -> None:
    """Terminal lines as an SVG, with a blank one above and below."""
    body = Col(*(live.styled(line) for line in [[], *lines, []]))
    save_frame(render(body, width, len(lines) + 2), OUT / name)


def fit(svg: Path) -> None:
    """Keep the columns, whatever font the reader has.

    Every run of text gets the width of its cells, and the arrow heads and
    borders, often taken from another font, get a place of their own.
    """

    def placed(found: re.Match[str]) -> str:
        column, texts = float(found[2]), []
        for part in re.split("([│◀▶])", html.unescape(found[4])):
            width = len(part) * CELL_W
            if part.strip():
                texts.append(
                    f'<text x="{column:.1f}"{found[3]} textLength="{width:.1f}">'
                    f"{html.escape(part)}</text>"
                )
            column += width
        return "".join(texts)

    text = svg.read_text(encoding="utf-8")
    text = re.sub(r'(<text x="([\d.]+)")([^>]*)>([^<]*)</text>', placed, text)
    width, height = (
        int(side) for side in re.findall(r'viewBox="0 0 (\d+) (\d+)"', text)[0]
    )
    full = f'width="{width + 2 * MARGIN}" height="{height + 2 * MARGIN}"'
    text = text.replace(
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}"',
        f'{full} viewBox="{-MARGIN} {-MARGIN} {width + 2 * MARGIN} {height + 2 * MARGIN}"',
    ).replace('<rect width="100%"', f'<rect x="{-MARGIN}" y="{-MARGIN}" width="100%"')
    svg.write_text(text, encoding="utf-8")


def shoot(app, size: tuple[int, int], drive) -> None:
    app.run(headless=True, size=size, autopilot=drive)


def parsed(*argv: str):
    args = command._parser().parse_args(argv)
    args.transport = "udp"
    return args


def call_screens() -> None:
    args = parsed("call", f"sip:600@{SERVER}", "--aor", "sip:alice@127.0.0.1")
    args.dtmf = "123#"
    for name, size in (("call-screen.svg", (80, 17)), ("sip-ladder.svg", (80, 36))):
        job = CallJob(args)
        job.live, job.pcm = True, AUDIO

        async def drive(pilot, name=name) -> None:
            await pilot.wait_for("in call", timeout=10)
            await pilot.pause(4)
            if name == "sip-ladder.svg":
                await pilot.press("l", "up", "up")
                await pilot.pause(0.5)
            pilot.screenshot(OUT / name)
            await pilot.press("q")
            await pilot.pause(1)
            await pilot.press("q")

        shoot(
            live.screen(job, lambda job=job: command._run(args, None, job)), size, drive
        )


async def callers() -> None:
    """One call that ends, then one that stays, to the answering screen."""
    target = f"sip:1002@127.0.0.1:{ANSWERING}"
    for user, seconds in (("1001", 2), ("1003", 30)):
        aor = f"sip:{user}@127.0.0.1"
        async with (
            AsyncUserAgent(aor, local_address=LOCAL) as ua,
            RtpSession(LOCAL) as rtp,
            ua.call(target, rtp),
        ):
            await asyncio.sleep(0.5)
            await rtp.send_dtmf("4")
            await rtp.send_dtmf("2")
            await asyncio.sleep(seconds)


def answer_screen(peer: Peer) -> None:
    args = parsed("answer", "--aor", f"sip:1002@{SERVER}", "--ring", "0.5")
    args.port = ANSWERING
    job = AnswerJob(args)
    job.live = True

    async def drive(pilot) -> None:
        await pilot.wait_for("registered", timeout=10)
        calls = asyncio.run_coroutine_threadsafe(callers(), peer.loop)
        await pilot.pause(7)
        pilot.screenshot(OUT / "answer-screen.svg")
        calls.cancel()
        await pilot.pause(1)
        await pilot.press("q")

    shoot(live.screen(job, lambda: command._run(args, None, job)), (90, 8), drive)


def watch_screen() -> None:
    args = parsed("watch", "1001", "1002", "1003", "--aor", f"sip:alice@{SERVER}")
    job = WatchJob(args)
    job.live = True

    async def drive(pilot) -> None:
        await pilot.wait_for("in call", timeout=10)
        await pilot.pause(1)
        pilot.screenshot(OUT / "watch-screen.svg")
        await pilot.press("q")

    shoot(live.screen(job, lambda: command._run(args, None, job)), (80, 8), drive)


def project(root: Path, scenario: str) -> None:
    for folder in ("scenarios", "envs"):
        (root / folder).mkdir(parents=True)
    (root / "scenarios" / "ivr.py").write_text(scenario, encoding="utf-8")
    env = f'aor = "sip:1001@127.0.0.1"\nivr = "sip:600@{SERVER}"\n'
    (root / "envs" / "lab.toml").write_text(env, encoding="utf-8")


def run_screen() -> None:
    """What `sipx run` leaves on the terminal."""
    args = parsed("run", "scenarios/")
    env = {"aor": "sip:1001@127.0.0.1", "ivr": f"sip:600@{SERVER}"}
    args.aor = env["aor"]
    job = RunJob(args, env, lambda hooks: command._agent(args, None, hooks))
    job.live = True
    asyncio.run(job.work())
    prompt = [("$ ", "muted"), "sipx run scenarios/ --env lab"]
    draw("run-screen.svg", [prompt, *job.summary()])


def bench_screens(peer: Peer) -> None:
    async def drive(pilot) -> None:
        await pilot.press("down", "enter")
        await pilot.press("ctrl+n")
        await pilot.pause(1)
        pilot.screenshot(OUT / "bench-new.svg")
        await pilot.press("esc")
        await pilot.pause(1)
        await pilot.press("f5")
        await pilot.wait_for("1 of 1 passed", timeout=15)
        await pilot.pause(1)
        await pilot.press("f3", "down", "down", "down")
        await pilot.pause(0.5)
        pilot.screenshot(OUT / "bench.svg")
        peer.busy = True
        await pilot.press("f5")
        await pilot.wait_for("0 of 1 passed", timeout=15)
        await pilot.press("f2")
        await pilot.pause(1)
        pilot.screenshot(OUT / "bench-failed.svg")
        await pilot.press("d")
        await pilot.pause(1)
        for _ in range(8):  # down to where the two runs part
            if "SIP/2.0 486" in pilot.screen():
                break
            await pilot.press("pgdn")
        pilot.screenshot(OUT / "bench-compare.svg")
        await pilot.press("esc", "ctrl+q")

    shoot(bench_app(Path("."), None), (124, 44), drive)
    peer.busy = False


def in_project(scenario: str, work) -> None:
    """Run ``work`` in a project folder that is removed afterwards."""
    with tempfile.TemporaryDirectory(dir=OUT) as temporary:
        project(Path(temporary) / "my-tests", scenario)
        with contextlib.chdir(Path(temporary) / "my-tests"):
            work()


@contextlib.asynccontextmanager
async def laddered(name: str, peer: str, **options):
    """An agent whose messages are drawn into ``name`` when the block ends."""
    ladder = Ladder(peer)
    async with AsyncUserAgent(
        "sip:alice@127.0.0.1",
        local_address=LOCAL,
        event_hooks=ladder.hooks(),
        **options,
    ) as ua:
        yield ua
        draw(name, ladder.lines(80), 77)


async def ladders() -> None:
    bob, ringing = f"sip:600@{SERVER}", f"sip:1003@{SERVER}"
    auth = ("alice", "example")
    async with laddered("ladder-register.svg", SERVER, auth=auth) as ua:
        await ua.register(f"sip:{SERVER}")
    async with (
        laddered("ladder-call.svg", bob) as ua,
        RtpSession(LOCAL) as rtp,
        ua.call(bob, rtp),
    ):
        await asyncio.sleep(1)
    async with laddered("ladder-cancel.svg", ringing) as ua:
        with contextlib.suppress(StatusError):
            async with RtpSession(LOCAL) as rtp:
                await ua.call(ringing, rtp, timeout=1)
        await asyncio.sleep(0.5)
    async with (
        laddered("ladder-hold.svg", bob) as ua,
        RtpSession(LOCAL) as rtp,
        ua.call(bob, rtp) as call,
    ):
        await asyncio.sleep(0.5)
        await call.hold()
        await asyncio.sleep(1)
        await call.resume()
        await asyncio.sleep(0.5)
    async with (
        laddered("ladder-transfer.svg", bob) as ua,
        RtpSession(LOCAL) as rtp,
        ua.call(bob, rtp) as call,
    ):
        transfer = await call.refer(f"sip:700@{SERVER}")
        await transfer.wait(timeout=10)
        await asyncio.sleep(0.5)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    vars(routing)["route_source"] = lambda remote_host: "127.0.0.1"
    vars(runs)["_COMMAND"] = LOOPBACK + runs._COMMAND
    peer = Peer()
    asyncio.run(ladders())
    call_screens()
    answer_screen(peer)
    watch_screen()
    in_project(SCENARIO + FAILING, run_screen)
    in_project(SCENARIO, lambda: bench_screens(peer))
    for svg in OUT.glob("*.svg"):
        fit(svg)


if __name__ == "__main__":
    main()
