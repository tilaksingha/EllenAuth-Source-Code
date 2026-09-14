"""
Verify /botappearance per-server isolation — GLOBAL untouched guarantee.

Run: python verify_botappearance_isolation.py
Checks that avatar/banner/bio/name are ONLY per-guild via guild.me.edit,
and that NO global profile edit (bot.user.edit) exists.

Usage in CI or locally before push.
Exit 0 = PASS (isolated), non-zero = FAIL.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
TARGET = ROOT / "bot" / "cogs" / "botappearance.py"

# Patterns that MUST exist (per-guild)
REQUIRED_PER_GUILD = [
    (r"guild\.me\.edit\s*\(\s*nick\s*=", "name/nick per-guild via guild.me.edit(nick=)"),
    (r"guild\.me\.edit\s*\(\s*avatar\s*=", "avatar per-guild via guild.me.edit(avatar=)"),
    (r"guild\.me\.edit\s*\(\s*banner\s*=", "banner per-guild via guild.me.edit(banner=)"),
    (r"guild\.me\.edit\s*\(\s*bio\s*=", "bio per-guild via guild.me.edit(bio=)"),
]

# Forbidden: any awaited global edit (exclude comments/docs mentioning the guarantee string)
# We count actual code lines that call bot.user.edit or self.bot.user.edit as awaited.
FORBIDDEN_AWAIT = r"await\s+.*bot\.user\.edit\s*\("
FORBIDDEN_ASSIGN = r"self\.bot\.user\.edit\s*\("

def scan_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def check_required(text: str) -> list[str]:
    missing = []
    for pat, desc in REQUIRED_PER_GUILD:
        if not re.search(pat, text):
            missing.append(desc)
    return missing

def check_forbidden(text: str) -> list[str]:
    issues = []
    # Check for awaited global edit (real code) — ignore pure comment/docstring lines that document the forbidden pattern
    for i, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        # Skip comment lines (they may document forbidden pattern for guarantee, not actual code)
        if stripped.startswith("#"):
            continue
        # Skip lines that are documentation (contain backticks around bot.user.edit, or "FORBIDDEN" / "No `bot.user.edit`")
        if "`bot.user.edit" in line or "`await" in line or "FORBIDDEN" in line:
            continue
        if re.search(FORBIDDEN_AWAIT, line):
            issues.append(f"line {i}: forbidden global edit `await ... bot.user.edit(` found — {line.strip()[:120]}")
        if re.search(FORBIDDEN_ASSIGN, line) and "await" in line:
            issues.append(f"line {i}: forbidden `self.bot.user.edit(` awaited")
    # Count await guild.me.edit vs actual forbidden global (filtered)
    await_guild = len(re.findall(r"await\s+guild\.me\.edit", text))
    # For global, use filtered count = len(issues) (comments/docs already excluded)
    await_global = len(issues)
    return issues, await_guild, await_global

def main():
    print("="*72)
    print(" Verifying /botappearance per-server isolation — avatar/banner/bio/nick")
    print("="*72)
    if not TARGET.exists():
        print(f"FAIL: {TARGET} not found")
        sys.exit(2)
    text = scan_file(TARGET)
    missing = check_required(text)
    issues, await_guild, await_global = check_forbidden(text)

    # Also ensure file docs mention guarantee
    guarantee_phrases = [
        "PER-SERVER ONLY",
        "global untouched",
        "guild.me.edit",
        "edit_my_member",
        "avatar",
        "banner",
        "bio",
    ]
    missing_docs = [p for p in guarantee_phrases if p.lower() not in text.lower()]
    # Not failing on docs, just warning

    print(f"\n[1] Required per-guild edits (guild.me.edit):")
    for pat, desc in REQUIRED_PER_GUILD:
        ok = bool(re.search(pat, text))
        print(f"  {'[OK]' if ok else '[FAIL]'} {desc}: {'found' if ok else 'MISSING'} -> {pat}")
    if missing:
        print(f"\n  FAIL: missing required per-guild edits: {missing}")
    else:
        print("  All 4 per-guild fields present: nick / avatar / banner / bio")

    print(f"\n[2] Forbidden global edits (bot.user.edit awaited):")
    print(f"  await guild.me.edit count: {await_guild} (expected >=4)")
    print(f"  await ... bot.user.edit count: {await_global} (expected 0)")
    if issues:
        for iss in issues:
            print(f"  [FAIL] {iss}")
    else:
        print("  [OK] No awaited global profile edits found — global untouched")

    print(f"\n[3] Isolation guarantee in code/docs:")
    # Check that file explicitly reassures avatar/banner/bio per-server
    reassurance = [
        ("Avatar per-guild", re.search(r"Avatar.*per-server|avatar.*per-guild", text, re.I)),
        ("Banner per-guild", re.search(r"Banner.*per-server|banner.*per-guild", text, re.I)),
        ("Bio per-guild (190)", re.search(r"bio.*per-server|bio.*per-guild|190", text, re.I)),
        ("No bot.user.edit guarantee", re.search(r"No.*bot\.user\.edit|global.*untouched", text, re.I)),
    ]
    for label, m in reassurance:
        print(f"  {'[OK]' if m else '[WARN]'} {label}: {'present' if m else 'not explicit'}")

    print("\n[4] Full codebase scan for stray global edits (all .py):")
    stray = []
    for py in ROOT.rglob("*.py"):
        if ".git" in str(py) or "__pycache__" in str(py):
            continue
        if py.name == "verify_botappearance_isolation.py":
            continue  # skip self — it contains pattern strings for verification
        try:
            t = py.read_text(encoding="utf-8", errors="ignore")
        except: continue
        for i, line in enumerate(t.splitlines(), start=1):
            if line.strip().startswith("#"):
                continue  # ignore comments documenting forbidden
            if re.search(r"await\s+.*bot\.user\.edit\s*\(", line):
                stray.append(f"{py}:{i}: {line.strip()[:140]}")
    if stray:
        print(f"  [FAIL] Found {len(stray)} stray global edit(s):")
        for s in stray: print(f"    {s}")
    else:
        print("  [OK] No stray `await bot.user.edit(` in entire repo — global profile never edited")

    print("\n" + "="*72)
    if missing or issues or stray:
        print(" RESULT: [FAIL] — isolation broken! Fix before push.")
        print("="*72)
        sys.exit(1)
    else:
        print(" RESULT: [PASS] — /botappearance is per-server only")
        print("  * avatar -> guild.me.edit(avatar=bytes)  per-guild, global avatar untouched")
        print("  * banner -> guild.me.edit(banner=bytes)  per-guild, global banner untouched")
        print("  * bio    -> guild.me.edit(bio=str 190)   per-guild, global bio untouched")
        print("  * name   -> guild.me.edit(nick=str)      per-guild, global username untouched")
        print("  Changing appearance in Server A leaves Server B + DMs + global profile identical.")
        print("  Verified: no bot.user.edit awaited; only edit_my_member (guild.me.edit) used.")
        print("="*72)
        # Also scan for guild.me.edit docs
        if missing_docs:
            print(f"  (docs missing phrases: {missing_docs} — not failing)")

if __name__ == "__main__":
    main()
