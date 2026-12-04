#!/usr/bin/env python3
"""Minimal language server for SPASS DFG files.

Reads the `functions[...]` and `predicates[...]` declarations of the open
file and offers them as completions with the right number of arguments,
e.g. `uccide` -> `uccide($1, $2)`. Standard library only.
"""

import json
import re
import sys

SYMBOL_LIST_RE = re.compile(r"\b(functions|predicates)\s*\[(.*?)\]\s*\.", re.S)
SYMBOL_RE = re.compile(r"\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*(-?\d+)\s*\)|([A-Za-z_][A-Za-z0-9_]*)")
COMMENT_RE = re.compile(r"%[^\n]*")

COMPLETION_KIND_FUNCTION = 3
COMPLETION_KIND_CONSTANT = 21
INSERT_TEXT_FORMAT_SNIPPET = 2

documents = {}


def parse_symbols(text):
    """Return a list of (kind, name, arity) declared in the file."""
    text = COMMENT_RE.sub("", text)
    symbols = []
    seen = set()
    for match in SYMBOL_LIST_RE.finditer(text):
        kind = "predicate" if match.group(1) == "predicates" else "function"
        for sym in SYMBOL_RE.finditer(match.group(2)):
            if sym.group(1):
                name, arity = sym.group(1), int(sym.group(2))
            else:
                # A bare name in a symbol list has unspecified arity.
                name, arity = sym.group(3), -1
            if (kind, name) not in seen:
                seen.add((kind, name))
                symbols.append((kind, name, arity))
    return symbols


def completion_item(kind, name, arity):
    if arity > 0:
        args = ", ".join(f"${i}" for i in range(1, arity + 1))
        insert = f"{name}({args})$0"
        label_detail = f"({', '.join('_' for _ in range(arity))})"
    elif arity < 0:
        insert = f"{name}($1)$0"
        label_detail = "(...)"
    else:
        insert = name
        label_detail = ""
    arity_text = "?" if arity < 0 else str(arity)
    return {
        "label": name,
        "labelDetails": {"detail": label_detail, "description": f"{kind}/{arity_text}"},
        "detail": f"{kind} {name}/{arity_text}",
        "kind": COMPLETION_KIND_CONSTANT if arity == 0 else COMPLETION_KIND_FUNCTION,
        "insertText": insert,
        "insertTextFormat": INSERT_TEXT_FORMAT_SNIPPET,
        "filterText": name,
        "sortText": f"0_{name}",
    }


def read_message():
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        line = line.decode("ascii").strip()
        if not line:
            break
        key, _, value = line.partition(":")
        headers[key.strip().lower()] = value.strip()
    length = int(headers.get("content-length", 0))
    body = sys.stdin.buffer.read(length)
    return json.loads(body)


def send(message):
    message["jsonrpc"] = "2.0"
    body = json.dumps(message).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def handle(message):
    method = message.get("method")
    params = message.get("params") or {}
    msg_id = message.get("id")

    if method == "initialize":
        send({
            "id": msg_id,
            "result": {
                "capabilities": {
                    "textDocumentSync": 1,  # full document on every change
                    "completionProvider": {"resolveProvider": False},
                },
                "serverInfo": {"name": "spass-lsp", "version": "0.1.0"},
            },
        })
    elif method == "textDocument/didOpen":
        doc = params["textDocument"]
        documents[doc["uri"]] = doc["text"]
    elif method == "textDocument/didChange":
        changes = params.get("contentChanges") or []
        if changes:
            documents[params["textDocument"]["uri"]] = changes[-1]["text"]
    elif method == "textDocument/didClose":
        documents.pop(params["textDocument"]["uri"], None)
    elif method == "textDocument/completion":
        text = documents.get(params["textDocument"]["uri"], "")
        items = [completion_item(*sym) for sym in parse_symbols(text)]
        send({"id": msg_id, "result": {"isIncomplete": False, "items": items}})
    elif method == "shutdown":
        send({"id": msg_id, "result": None})
    elif method == "exit":
        sys.exit(0)
    elif msg_id is not None:
        send({"id": msg_id, "error": {"code": -32601, "message": f"unsupported: {method}"}})


def main():
    while True:
        message = read_message()
        if message is None:
            break
        handle(message)


if __name__ == "__main__":
    main()
