"""Streaming JSON reader (stdlib only).

Walks a JSON document structurally and yields the elements of selected arrays one at a time,
so a multi-gigabyte export is never held in memory. Only the elements themselves and small
sibling values are decoded whole.

    for ctx, element in iter_arrays(fp, targets={"messages"}, descend={"chats", "list"}):
        ...

ctx is the list (outermost first) of dicts holding the sibling values already seen in each
enclosing object (e.g. a Telegram chat's "name", "id" that precede its "messages").
"""
import json

_WS = " \t\n\r"
_DEC = json.JSONDecoder()


class _Reader:
    def __init__(self, fp, chunk=1 << 20):
        self.fp, self.chunk = fp, chunk
        self.buf, self.pos, self.eof = "", 0, False

    def fill(self):
        if self.eof:
            return False
        data = self.fp.read(self.chunk)
        if not data:
            self.eof = True
            return False
        if self.pos > 0:
            self.buf = self.buf[self.pos:]
            self.pos = 0
        self.buf += data
        return True

    def peek(self):
        while True:
            while self.pos < len(self.buf) and self.buf[self.pos] in _WS:
                self.pos += 1
            if self.pos < len(self.buf):
                return self.buf[self.pos]
            if not self.fill():
                return ""

    def expect(self, ch):
        c = self.peek()
        if c != ch:
            raise ValueError("JSON: expected %r at offset ~%d, got %r" % (ch, self.pos, c))
        self.pos += 1

    def decode(self):
        self.peek()
        while True:
            if not self.eof and len(self.buf) - self.pos < min(65536, self.chunk):
                self.fill()
            try:
                obj, end = _DEC.raw_decode(self.buf, self.pos)
            except json.JSONDecodeError:
                if self.fill():
                    continue
                raise
            if end >= len(self.buf) and not self.eof:
                # a number or literal may continue in the next chunk
                if self.fill():
                    continue
            self.pos = end
            return obj


def iter_arrays(fp, targets, descend=(), chunk=1 << 20):
    r = _Reader(fp, chunk)
    c = r.peek()
    if c == "[":
        # a bare top-level array is itself the target
        yield from _array_elements(r, [])
        return
    yield from _object(r, [], set(targets), set(descend))


def _array_elements(r, ctx):
    r.expect("[")
    if r.peek() == "]":
        r.pos += 1
        return
    while True:
        yield ctx, r.decode()
        c = r.peek()
        r.pos += 1
        if c == "]":
            return
        if c != ",":
            raise ValueError("JSON: expected , or ] in array")


def _object(r, ctx, targets, descend):
    r.expect("{")
    mine = {}
    ctx = ctx + [mine]
    if r.peek() == "}":
        r.pos += 1
        return
    while True:
        key = r.decode()
        r.expect(":")
        c = r.peek()
        if key in targets and c == "[":
            yield from _array_elements(r, ctx)
        elif key in descend and c == "{":
            yield from _object(r, ctx, targets, descend)
        elif key in descend and c == "[":
            r.expect("[")
            if r.peek() == "]":
                r.pos += 1
            else:
                while True:
                    if r.peek() == "{":
                        yield from _object(r, ctx, targets, descend)
                    else:
                        r.decode()
                    c2 = r.peek()
                    r.pos += 1
                    if c2 == "]":
                        break
        else:
            mine[key] = r.decode()
        c = r.peek()
        r.pos += 1
        if c == "}":
            return
        if c != ",":
            raise ValueError("JSON: expected , or } in object")


def sniff(path, n=65536):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read(n)
