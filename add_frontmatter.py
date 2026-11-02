#!/home/steve/anaconda3/envs/general/bin/python
"""
add_frontmatter.py — add/refresh a Hugo YAML front matter block on stock notes.

Needs PyYAML, which lives in the conda env "general"
(/home/steve/anaconda3/envs/general). The shebang points at that
interpreter, so run the script directly, or explicitly:

  /home/steve/anaconda3/envs/general/bin/python add_frontmatter.py ...

Works out from the file itself:
  title  — first H1 (cleaned of "(stocks/FOO)," annotations); else the ticker
           stem; else a humanised slug
  date   — author date of the newest git commit touching the file (ISO 8601)
  tags   — existing tags preserved and de-duplicated; conventional tags inferred
           from the filename and the body text
  type   — "stock" for ticker-shaped filenames, "note" otherwise
  ticker — the symbol part of the filename, only for ticker-shaped files
  draft  — false

Existing front matter is merged, never blindly stomped: keys the script doesn't
own survive untouched, and a key that is already present keeps its value unless
--force is passed.

Usage
  python3 add_frontmatter.py FILE [FILE ...]
  python3 add_frontmatter.py --dir stocks --dry-run
  python3 add_frontmatter.py --dir stocks --no-date
  python3 add_frontmatter.py --dir stocks --only-missing

Exit codes: 0 ok, 1 error, 2 nothing changed under --only-missing
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# filename classification
# --------------------------------------------------------------------------

# Exchange suffixes used in this repo: .T .TO .HK .TYO .TSE .TK .KRX .PA
# .BVME .TSX .NK .O .TAIPEI  — plus plain US symbols with optional class suffix.
TICKER_STEM = re.compile(r"^(?:\d{3,5}[A-Z]{0,2}|[A-Z]{1,6})(?:[.-][A-Za-z]{1,6})?$")

# Files that are clearly not a single security.
NOT_A_TICKER = {
    "optical", "2025_ideas", "private-credit-plays", "private_credit_plays",
    "index", "readme", "watchlist", "notes",
}

SUFFIX_MARKET = {
    "HK": "market/hong-kong", "T": "market/tokyo", "TYO": "market/tokyo",
    "TSE": "market/tokyo", "TK": "market/tokyo", "NK": "market/nagoya",
    "TO": "market/canada", "TSX": "market/canada", "V": "market/canada",
    "KRX": "market/korea", "PA": "market/paris", "BVME": "market/milan",
    "TAIPEI": "market/taipei", "L": "market/london", "AX": "market/australia",
    "DE": "market/germany",
}

US_SYMBOLS = set("""
AAOI AAG AAL AAON AAPL ABL ABR ACN ADM ADN AEO AER AERO AFM AFRM AGL AGR
AHCO AI AIRS AKAN ALGM ALGN ALOT ALT AMAL AMC AMKR AMPH AMRK AMRS AMTX APLD
APLS APP APRN ARB ARCC ARLO ASML ASPI ASR ASTS ATEC ATGE ATLX ATX AUR AURC
AVAV AVGO AX AXSM AYTU BABA BIDU CAT CELH CLSK CLOV CMG CRWD CVNA DDOG DKS
DLO ENPH ETSY F FSLR GME GOOG GOOGL GSAT HOOD INTC IONQ JOBY LCID LULU MARA
META MSFT NFLX NIO NKE NU NVDA ONON OPEN ORCL PFE PLTR PLUG PTON PYPL RBLX
RIOT RIVN ROKU SBUX SHOP SNAP SOFI SPCE TSM TSLA TTD UBER UPST VZ WBD WKHS
XPEV ZM ZS
""".split())

# --------------------------------------------------------------------------
# body heuristics
# --------------------------------------------------------------------------

H1 = re.compile(r"^#\s+(.+?)\s*$", re.M)
STEM_ANNOTATION = re.compile(r"\s*\((?:stocks/)?[0-9A-Za-z.\-]+\)\s*,?\s*")
PRICE_LINE = re.compile(r"^\d{4}-\d{2}-\d{2}\s+[A-Z]{3}\s+[\d.,]+", re.M)

SELL_WORDS = re.compile(
    r"\b(shorts?|shorting|overvalued|over-valued|fraud\w*|investigative|"
    r"critical|bubble|overpriced|sell|bear|bearish|ponzi|dilut\w*)\b", re.I)
BUY_WORDS = re.compile(
    r"\b(longs?|undervalued|buy|bull|bullish|moat|monopol\w*|cheap|"
    r"asymmetr\w*|opportunit\w*)\b", re.I)

THESES = {
    "monopoly": r"\bmonopol\w*",
    "moat": r"\bmoat\b",
    "first-mover": r"\bfirst[-\s]mover\b",
    "turnaround": r"\bturnaround\b",
    "cyclical": r"\bcyclical\b",
    "serial-acquirer": r"\bserial[-\s]acquirer\b",
}


def looks_like_ticker(stem: str) -> bool:
    if stem.lower() in NOT_A_TICKER or not TICKER_STEM.match(stem):
        return False
    # all-lowercase stems longer than three characters are words, not symbols
    if stem.islower() and len(stem) > 3:
        return False
    return True


def split_stem(stem: str) -> tuple[str, str | None]:
    """'2151.TO' -> ('2151', 'TO');  'AAOI' -> ('AAOI', None)."""
    if "." in stem:
        base, _, suffix = stem.rpartition(".")
        return base, suffix.upper()
    return stem, None


def humanise(stem: str) -> str:
    return re.sub(r"[_\-.]+", " ", stem).strip().title()


# --------------------------------------------------------------------------
# YAML (PyYAML, from the conda "general" env)
# --------------------------------------------------------------------------

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit(
        "PyYAML not found. Run it with the conda env interpreter:\n"
        "  /home/steve/anaconda3/envs/general/bin/python add_frontmatter.py ..."
    )


def parse_front_matter(block: str) -> dict:
    """Existing header as a plain mapping."""
    try:
        data = yaml.safe_load(block) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"unparseable front matter: {exc}") from exc
    if isinstance(data, dict):
        return data
    if isinstance(data, list):          # bare tag list, as in some old notes
        return {"tags": data}
    return {}


def render_front_matter(data: dict) -> str:
    """Serialise with a stable key order; tags on one flow line."""
    order = ["title", "date", "type", "ticker", "tags", "draft"]
    keys = [k for k in order if k in data] + [k for k in data if k not in order]

    tags = data.get("tags")
    scalar_part = {k: data[k] for k in keys if k != "tags"}
    rendered = yaml.safe_dump(
        scalar_part, sort_keys=False, allow_unicode=True,
        default_flow_style=False, width=100,
    ).splitlines()

    if tags is not None:
        tags = [str(t) for t in (tags if isinstance(tags, list) else [tags])]
        tag_line = "tags: []" if not tags else "tags: [" + ", ".join(tags) + "]"
        # sit tags between date and type, matching the existing house style
        pos = 1
        for i, line in enumerate(rendered):
            if line.startswith(("date:", "title:")):
                pos = i + 1
        rendered.insert(pos, tag_line)

    return "---\n" + "\n".join(rendered) + "\n---\n"


# --------------------------------------------------------------------------
# git
# --------------------------------------------------------------------------

def repo_root(path: Path) -> Path:
    for candidate in (path.resolve().parent, *path.resolve().parents):
        if (candidate / ".git").exists():
            return candidate
    return path.resolve().parent


def last_commit_iso(path: Path) -> str | None:
    """Author date (ISO 8601) of the newest commit touching path."""
    root = repo_root(path)
    try:
        rel = path.resolve().relative_to(root)
    except ValueError:
        rel = path
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%aI", "--", str(rel)],
            capture_output=True, text=True, timeout=20, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    stamp = proc.stdout.strip()
    if not stamp:
        return None
    try:
        return dt.datetime.fromisoformat(stamp).isoformat()
    except ValueError:
        return stamp


# --------------------------------------------------------------------------
# inference
# --------------------------------------------------------------------------

def title_from_h1(body: str) -> str | None:
    for raw in H1.findall(body):
        cleaned = STEM_ANNOTATION.sub(" ", raw).strip(" ,;:-")
        cleaned = re.sub(r"\s{2,}", " ", cleaned)
        if cleaned:
            return cleaned
    return None


def build_title(path: Path, body: str) -> str:
    return title_from_h1(body) or humanise(path.stem)


def normalise_tags(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    out, seen = [], set()
    for item in value:
        tag = str(item).strip().strip('"').strip("'")
        if tag and tag not in seen:
            seen.add(tag)
            out.append(tag)
    return out


def infer_tags(path: Path, body: str) -> list[str]:
    tags: list[str] = []
    stem = path.stem

    if looks_like_ticker(stem):
        tags.append("focus/security")

    base, suffix = split_stem(stem)
    if suffix and suffix in SUFFIX_MARKET:
        tags.append(SUFFIX_MARKET[suffix])
    elif base in US_SYMBOLS:
        tags.append("market/united-states")

    if PRICE_LINE.search(body):
        tags.append("tracked")

    long_hits = len(BUY_WORDS.findall(body))
    short_hits = len(SELL_WORDS.findall(body))
    if short_hits > long_hits:
        tags.append("potential/short")
    elif long_hits > short_hits:
        tags.append("potential/long")

    for name, pattern in THESES.items():
        if re.search(pattern, body, re.I):
            tags.append("thesis/" + name)

    if re.search(r"\b(?:HKEX|Hong Kong)\b|\b\d{4}\.HK\b", body):
        tags.append("market/hong-kong")

    seen, out = set(), []
    for tag in tags:
        if tag not in seen:
            seen.add(tag)
            out.append(tag)
    return out


# --------------------------------------------------------------------------
# file processing
# --------------------------------------------------------------------------

FM_RE = re.compile(r"\A\ufeff?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*\r?\n", re.S)


def split_document(text: str) -> tuple[dict, str, bool]:
    match = FM_RE.match(text)
    if not match:
        return {}, text, False
    return parse_front_matter(match.group(1)), text[match.end():], True


def process(path: Path, *, force: bool, set_date: bool,
            dry_run: bool) -> tuple[str, str]:
    raw = path.read_text(encoding="utf-8", errors="surrogateescape")
    existing, body, _ = split_document(raw)
    merged = dict(existing)

    if force or not str(merged.get("title", "") or "").strip():
        merged["title"] = build_title(path, body)
    else:
        merged["title"] = str(merged["title"]).strip()

    if set_date and (force or "date" not in merged):
        stamp = last_commit_iso(path)
        if stamp:
            merged["date"] = stamp

    stem = path.stem
    if force or "type" not in merged:
        merged["type"] = "stock" if looks_like_ticker(stem) else "note"
    if looks_like_ticker(stem) and (force or "ticker" not in merged):
        merged["ticker"] = split_stem(stem)[0]
    if force or "draft" not in merged:
        merged["draft"] = False

    inferred = infer_tags(path, raw)
    merged["tags"] = sorted(set(normalise_tags(merged.get("tags"))) | set(inferred))

    new_text = render_front_matter(merged) + body.lstrip("\n")
    if new_text == raw:
        return path.name, "unchanged"
    if dry_run:
        return path.name, "would update:\n    " + \
            render_front_matter(merged).rstrip().replace("\n", "\n    ")

    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(new_text, encoding="utf-8", errors="surrogateescape")
    os.replace(tmp, path)
    return path.name, "updated"


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Add or refresh Hugo YAML front matter on markdown notes.")
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--dir", action="append", type=Path,
                        help="directory of .md files (repeatable)")
    parser.add_argument("--force", action="store_true",
                        help="rewrite title/date/type/ticker; merge tags")
    parser.add_argument("--no-date", dest="set_date", action="store_false",
                        help="do not set or update date")
    parser.add_argument("--only-missing", action="store_true",
                        help="skip files that already have front matter")
    parser.add_argument("--dry-run", action="store_true",
                        help="report changes without writing")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    targets = list(args.files)
    for directory in args.dir or []:
        targets.extend(sorted(p for p in directory.glob("*.md") if p.is_file()))
    if not targets:
        parser.error("no input files (pass files or --dir)")

    changed = skipped = failed = 0
    for path in targets:
        if not path.is_file():
            print(f"[missing] {path}", file=sys.stderr)
            failed += 1
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="surrogateescape")
        except OSError as exc:
            print(f"[error]   {path}: {exc}", file=sys.stderr)
            failed += 1
            continue
        if args.only_missing and FM_RE.match(text):
            skipped += 1
            continue
        try:
            name, status = process(path, force=args.force,
                                    set_date=args.set_date,
                                    dry_run=args.dry_run)
        except Exception as exc:  # noqa: BLE001 - report, keep going
            print(f"[error]   {path.name}: {type(exc).__name__}: {exc}",
                  file=sys.stderr)
            failed += 1
            continue
        if status == "unchanged":
            skipped += 1
        else:
            changed += 1
            if not args.quiet:
                print(f"[{path.name}] {status}")

    verb = "would change" if args.dry_run else "changed"
    print(f"--- {verb} {changed}, unchanged/skipped {skipped}, "
          f"errors {failed} (of {len(targets)})")
    if failed:
        return 1
    if args.only_missing and not changed:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
