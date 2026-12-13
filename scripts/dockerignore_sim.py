#!/usr/bin/env python3
"""Simulate Docker .dockerignore matching with correct semantics and validate
against ground truth (sdk/python/librefang/__init__.py is known to be in the
working build context, so a correct simulator MUST report it INCLUDED).

Rules: each line is matched against the file's full relative path AND each
ancestor directory prefix. A glob like `sdk/*` therefore excludes everything
under sdk/. Last matching pattern wins; no match => included (Docker default).
"""
import fnmatch
import os

ROOT = "/workspaces/librefang"


def load_patterns():
    pats = []
    with open(os.path.join(ROOT, ".dockerignore")) as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            neg = line.startswith("!")
            body = line[1:] if neg else line
            pats.append((neg, body.rstrip("/")))
    return pats


def is_included(relpath, pats):
    parts = relpath.split("/")
    prefixes = ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]
    decision = None
    for neg, pat in pats:
        hit = False
        if pat.endswith("*"):
            hit = any(fnmatch.fnmatch(pfx, pat) or fnmatch.fnmatch(relpath, pat) for pfx in prefixes)
        else:
            hit = (pat in prefixes) or (relpath == pat) or relpath.startswith(pat + "/")
        if hit:
            decision = not neg
    return decision is None or decision


def main():
    pats = load_patterns()
    print("Ground-truth validation (MUST be INCLUDED in the working build):")
    for t in ["sdk/python/librefang/__init__.py", "crates/librefang-channels/src/embedded_sdk.rs"]:
        inc = is_included(t, pats)
        print(f"  [{'OK' if inc else 'WRONG'}] {'INCLUDED' if inc else 'excluded':8}  {t}")
    print()
    print("Targets under test:")
    for t in ["sdk/python/pyproject.toml", "sdk/python/setup.py", "sdk/python/README.md"]:
        inc = is_included(t, pats)
        print(f"  {'INCLUDED' if inc else 'excluded':8}  {t}")


if __name__ == "__main__":
    main()
