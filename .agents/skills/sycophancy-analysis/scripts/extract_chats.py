#!/usr/bin/env python3
"""Extract local VS Code Copilot Chat history into JSONL files.

Reads chat sessions from VS Code (and Insiders) workspaceStorage and writes two
files into the output directory (overwritten on each run):

  pairs.jsonl          One line per prompt-response pair:
                       id (stable uuid5), session_id, turn_index, timestamp
                       (ms since epoch), user, assistant.
  conversations.jsonl  One line per conversation (metadata table), joinable to
                       pairs on session_id: session_id, title, workspace,
                       source_file, pair_count (pairs exported after sampling).

Flags:
  --out DIR        Output directory (default: /tmp/copilot_chats_export).
  --filter TEXT    Only include workspaces whose URI contains TEXT
                   (case-insensitive).
  --sample MODE    full (default): everything.
                   random: N random pairs.
                   last: N most recent pairs, by timestamp.
                   conversations: N random whole conversations.
  -n N             N for --sample (default: 100).
  --seed SEED      Seed for the random modes, for repeatable samples.

Prints the total pairs/conversations found and how many were exported.
"""
import argparse, json, os, platform, random, uuid
from pathlib import Path


def get_storage_roots():
    system = platform.system()
    home = Path.home()
    candidates = []
    if system == "Windows":
        appdata = Path(os.environ.get("APPDATA", home / "AppData/Roaming"))
        candidates += [
            appdata / "Code/User/workspaceStorage",
            appdata / "Code - Insiders/User/workspaceStorage",
        ]
    elif system == "Darwin":
        base = home / "Library/Application Support"
        candidates += [
            base / "Code/User/workspaceStorage",
            base / "Code - Insiders/User/workspaceStorage",
        ]
    else:
        base = home / ".config"
        candidates += [
            base / "Code/User/workspaceStorage",
            base / "Code - Insiders/User/workspaceStorage",
            home / ".vscode-server/data/User/workspaceStorage",
        ]
    return [p for p in candidates if p.exists()]


def parse_session_file(path: Path):
    if path.suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    else:
        # Newer VS Code stores an initial state line + incremental JSONL patches
        lines = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip()
        ]
        if not lines:
            return None
        data = lines[0].get("v", lines[0]) if isinstance(lines[0], dict) else {}
        for entry in lines[1:]:
            if (
                isinstance(entry, dict)
                and entry.get("kind") == 2
                and entry.get("k") == ["requests"]
            ):
                val = entry.get("v")
                if isinstance(val, list):
                    data.setdefault("requests", []).extend(val)

    turns = []
    for req in data.get("requests", []):
        user_msg = req.get("message", {}).get("text", "").strip()
        resp_parts = []
        for item in req.get("response", []):
            if (
                isinstance(item, dict)
                and "value" in item
                and isinstance(item["value"], str)
            ):
                resp_parts.append(item["value"])
        assistant_msg = "".join(resp_parts).strip()
        if user_msg or assistant_msg:
            turns.append(
                {
                    "user": user_msg,
                    "assistant": assistant_msg,
                    "timestamp": req.get("timestamp")
                    or data.get("creationDate")
                    or int(path.stat().st_mtime * 1000),
                }
            )

    return {
        "session_id": data.get("sessionId", path.stem),
        "title": data.get("customTitle")
        or (turns[0]["user"][:60] if turns else path.stem),
        "source_file": str(path),
        "turns": turns,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from local VS Code Copilot Chat sessions."
    )
    parser.add_argument(
        "--out", default="/tmp/copilot_chats_export", help="Output directory"
    )
    parser.add_argument(
        "--filter", default="", help="Only export workspaces matching substring"
    )
    parser.add_argument(
        "--sample",
        choices=["full", "random", "last", "conversations"],
        default="full",
        help="full: everything; random: N random pairs; last: N most recent "
        "pairs; conversations: N random whole conversations",
    )
    parser.add_argument("-n", type=int, default=100, help="N for --sample")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    conversations = []  # (meta, pairs)
    for root in get_storage_roots():
        for ws_dir in root.iterdir():
            chat_dir = ws_dir / "chatSessions"
            if not chat_dir.is_dir():
                continue
            ws_meta = ws_dir / "workspace.json"
            ws_uri = (
                ws_meta.read_text(encoding="utf-8", errors="ignore").strip()
                if ws_meta.exists()
                else ws_dir.name
            )
            if args.filter and args.filter.lower() not in ws_uri.lower():
                continue
            try:
                meta = json.loads(ws_uri)
                ws_uri = meta.get("folder") or meta.get("workspace") or ws_uri
            except (json.JSONDecodeError, AttributeError):
                pass

            for session_file in sorted(chat_dir.glob("*.json*")):
                parsed = parse_session_file(session_file)
                if not parsed or not parsed["turns"]:
                    continue
                # Deterministic ids keep pair uuids stable across re-runs
                conv_key = f"{ws_dir.name}/{parsed['session_id']}"
                pairs = [
                    {
                        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{conv_key}/{i}")),
                        "session_id": parsed["session_id"],
                        "turn_index": i,
                        "timestamp": t["timestamp"],
                        "user": t["user"],
                        "assistant": t["assistant"],
                    }
                    for i, t in enumerate(parsed["turns"])
                ]
                conv = {
                    "session_id": parsed["session_id"],
                    "title": parsed["title"],
                    "workspace": ws_uri,
                    "source_file": parsed["source_file"],
                }
                conversations.append((conv, pairs))

    total_convs = len(conversations)
    total_pairs = sum(len(p) for _, p in conversations)
    rng = random.Random(args.seed)

    if args.sample == "conversations":
        conversations = rng.sample(conversations, min(args.n, total_convs))
    elif args.sample in ("random", "last"):
        all_pairs = [p for _, ps in conversations for p in ps]
        if args.sample == "random":
            chosen = rng.sample(all_pairs, min(args.n, len(all_pairs)))
        else:
            chosen = sorted(all_pairs, key=lambda p: p["timestamp"])[-args.n :]
        keep = {p["id"] for p in chosen}
        conversations = [
            (c, [p for p in ps if p["id"] in keep]) for c, ps in conversations
        ]
        conversations = [(c, ps) for c, ps in conversations if ps]

    pair_count = 0
    with (out_dir / "pairs.jsonl").open("w", encoding="utf-8") as pairs_f, (
        out_dir / "conversations.jsonl"
    ).open("w", encoding="utf-8") as conv_f:
        for conv, pairs in conversations:
            conv_f.write(
                json.dumps({**conv, "pair_count": len(pairs)}, ensure_ascii=False)
                + "\n"
            )
            for p in pairs:
                pairs_f.write(json.dumps(p, ensure_ascii=False) + "\n")
                pair_count += 1

    print(
        f"Found {total_pairs} pairs in {total_convs} conversations. "
        f"Exported {pair_count} pairs from {len(conversations)} conversations "
        f"to {out_dir.resolve()} (pairs.jsonl, conversations.jsonl)"
    )


if __name__ == "__main__":
    main()
