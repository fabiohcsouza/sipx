"""SIP messages, sans-I/O: URIs, headers, requests and responses (RFC 3261 §7).

Everything here turns bytes into objects and back, bounded by
`sipx.core.Limits`; nothing does I/O.

* `sipx.core.message.uri`: SIP, SIPS and tel URIs, name-addr (§19, RFC 3966).
* `sipx.core.message.headers`: the ordered header list, Via, CSeq and the
  compact forms (§7.3, §20).
* `sipx.core.message.status`: status codes, reason phrases, method names.
* `sipx.core.message.framing`: split a TCP/TLS byte stream into messages
  (§18.3) and the RFC 5626 keep-alives.
* [`Request`][sipx.Request], [`Response`][sipx.Response], `parse_message` and
  `serialize_message`, re-exported here from the model module.
"""

from sipx.core.message.headers import Headers
from sipx.core.message.model import (
    Message,
    ParseIssue,
    Request,
    Response,
    TransportName,
    bad_request,
    new_branch,
    new_call_id,
    new_tag,
    option_tags,
    parse_message,
    serialize_message,
)
from sipx.core.message.uri import URI, NameAddress

__all__ = [
    "URI",
    "Headers",
    "Message",
    "NameAddress",
    "ParseIssue",
    "Request",
    "Response",
    "TransportName",
    "bad_request",
    "new_branch",
    "new_call_id",
    "new_tag",
    "option_tags",
    "parse_message",
    "serialize_message",
]
