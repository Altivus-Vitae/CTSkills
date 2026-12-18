#!/usr/bin/env python3
"""Structural preflight for CT general-purpose distributions; not a behavioural test."""
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
NATIVE = [
    "SKILL.md",
    "plugins/cognitive-thermals/skills/cognitive-thermals/SKILL.md",
    "platforms/github-copilot/cognitive-thermals/SKILL.md",
    "platforms/grok/cognitive-thermals/SKILL.md",
    "platforms/perplexity/cognitive-thermals/SKILL.md",
]
PROMPT = [
    "instructions-full.md",
    "instructions-customgpt.md",
    "instructions-compact.md",
    "platforms/microsoft-365-copilot/cognitive-thermals/instructions.md",
]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def body(path):
    parts = read(path).split("---", 2)
    assert len(parts) == 3 and not parts[0], f"Missing frontmatter: {path}"
    return parts[2]

def main():
    ref = (ROOT / NATIVE[0]).read_bytes()
    assert (ROOT / NATIVE[1]).read_bytes() == ref, "Claude and Codex source differ"
    assert all(body(p) == body(NATIVE[0]) for p in NATIVE), "Native behavioural bodies drifted"
    assert all(read(p) == read(NATIVE[2]) for p in NATIVE[2:]), "Peer native variants drifted"
    with ZipFile(ROOT / "cognitive-thermals.skill") as pkg:
        assert pkg.testzip() is None, "Corrupt .skill package"
        assert pkg.read("cognitive-thermals/SKILL.md") == ref, "Stale Claude archive"
    for path, limit in [(PROMPT[1], 8000), (PROMPT[2], 1500), (PROMPT[3], 8000)]:
        n = len(read(path))
        assert n <= limit, f"{path}: {n} exceeds project budget {limit}"
        print(f"{path}: {n}/{limit} chars")
    for p in NATIVE + PROMPT:
        s = read(p).lower()
        for term in ["calibrate", "commit", "fly", "recalibrate", "recover",
                     "second confirmation", "reflection", "provisional",
                     "scope", "research edition"]:
            assert term in s, f"{p}: missing structural marker '{term}'"
        assert "after the user deliberately confirms" not in s, f"{p}: stale confirmation gate"
    print("PASS: native parity, packaged source, budgets and structural markers.")
    print("No live platform behaviour evaluated.")

if __name__ == "__main__":
    main()
