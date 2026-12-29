# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.12,<2", "httpx>=0.28,<1"]
# ///
"""Fabloud stdio MCP server and Python automation client."""

import argparse
import os
import time
from pathlib import Path
from uuid import UUID

import httpx
from mcp.server.fastmcp import FastMCP

server = FastMCP("Fabloud")


def request(path="", payload=None):
    base = os.getenv("FABLOUD_URL", "https://fabloud.com").rstrip("/")
    key = os.environ["FABLOUD_API_KEY"]
    response = httpx.request(
        "GET" if payload is None else "POST",
        base + "/api/v1/automation/books" + path,
        headers={"Authorization": f"Bearer {key}"},
        json=payload,
        timeout=90,
    )
    if response.is_error:
        message = response.json().get("detail")
        raise ValueError(f"HTTP {response.status_code}: {message if isinstance(message, str) else 'Invalid input'}")
    return response.json()


@server.tool()
def add_book(title: str, text: str, rights_confirmed: bool) -> dict[str, object]:
    """Import text for free only after the user confirms processing and narration rights."""
    return request(payload={"title": title, "text": text, "rights_confirmed": rights_confirmed})


@server.tool()
def chapter_status(book_id: UUID, number: int) -> dict[str, object]:
    """Get status and quote in hundredths of Echo, or the finished audio URL."""
    return request(f"/{book_id}/chapters/{number}")


@server.tool()
def generate_audio(book_id: UUID, number: int, max_units: int, rights_confirmed: bool) -> dict[str, object]:
    """Spend up to max_units (100 per Echo) on one chapter. Require explicit rights and budget approval."""
    return request(f"/{book_id}/chapters/{number}", {
        "max_units": max_units, "rights_confirmed": rights_confirmed,
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--confirm-rights", action="store_true")
    parser.add_argument("--max-units", type=int)
    args = parser.parse_args()
    if not args.file:
        server.run(transport="stdio")
        return
    if not args.confirm_rights:
        parser.error("Confirm processing and narration rights with --confirm-rights")
    book = add_book(args.file.stem, args.file.read_text(encoding="utf-8"), True)
    print(book, flush=True)
    if not book["chapters"]:
        raise SystemExit("No narrative chapters")
    target = UUID(book["book_id"]), book["chapters"][0]
    state = chapter_status(*target)
    print(state, flush=True)
    if args.max_units is None:
        return
    if state["status"] in ("idle", "failed"):
        state = generate_audio(*target, args.max_units, True)
    for _ in range(360):
        if state["status"] == "ready":
            print(state["audio_url"])
            return
        if state["status"] != "processing":
            raise SystemExit(str(state))
        time.sleep(5)
        state = chapter_status(*target)
    raise SystemExit("Still processing. Poll chapter_status with the printed book ID.")


if __name__ == "__main__":
    main()
