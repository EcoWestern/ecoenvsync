from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

KEY_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$")

def parse_env(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = KEY_RE.match(line)
        if not m:
            continue
        k, v = m.group(1), m.group(2)
        out[k] = v
    return out

def load(path: Path) -> tuple[str, dict[str, str]]:
    if not path.exists():
        return "", {}
    txt = path.read_text(encoding="utf-8", errors="replace")
    return txt, parse_env(txt)

def cmd_check(args: argparse.Namespace) -> int:
    ex_txt, ex = load(Path(args.example))
    env_txt, env = load(Path(args.env))
    missing = [k for k in ex.keys() if k not in env]
    extra = [k for k in env.keys() if k not in ex]

    if missing:
        print("Missing keys:")
        for k in missing:
            print(f"  - {k}")
    else:
        print("Missing keys: none")

    if extra:
        print("Extra keys (in .env but not in example):")
        for k in extra:
            print(f"  - {k}")
    else:
        print("Extra keys: none")

    return 0 if not missing else 1

def cmd_sync(args: argparse.Namespace) -> int:
    ex_path = Path(args.example)
    env_path = Path(args.env)

    _, ex = load(ex_path)
    env_txt, env = load(env_path)

    if not ex:
        print("ecoenvsync: example file has no parseable keys", file=sys.stderr)
        return 2

    missing = [k for k in ex.keys() if k not in env]
    if not missing:
        print("ecoenvsync: nothing to sync (no missing keys)")
        return 0

    # Append missing keys to end of file, preserving example values/comments lightly
    lines = [env_txt.rstrip("\n")] if env_txt.strip() else []
    lines.append("\n# Added by ecoenvsync")
    for k in missing:
        lines.append(f"{k}={ex[k] if ex[k] else ''}".rstrip())
    out = "\n".join(lines).lstrip("\n") + "\n"
    env_path.write_text(out, encoding="utf-8")
    print(f"Synced {len(missing)} key(s) into {env_path}")
    return 0

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ecoenvsync", description="Compare and sync .env files.")
    p.add_argument("--example", default=".env.example")
    p.add_argument("--env", default=".env")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="Show missing/extra keys.")
    sub.add_parser("sync", help="Append missing keys to .env (no overwrite).")
    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "check":
        return cmd_check(args)
    if args.cmd == "sync":
        return cmd_sync(args)
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
