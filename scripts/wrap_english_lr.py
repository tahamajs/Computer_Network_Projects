#!/usr/bin/env python3
"""
wrap_english_lr.py

Scan a LaTeX file and wrap runs of ASCII (Latin) text containing English letters
with \lr{...} so they render left-to-right in a Persian document.

Usage:
  python3 scripts/wrap_english_lr.py path/to/report_per.tex [--inplace]

By default writes a new file with suffix .lr.tex and leaves the original intact.
Use --inplace to overwrite the original (a backup with .bak is created).

Heuristics used:
- Skip content inside existing \lr{...} and common verbatim-like environments
  (verbatim, Verbatim, lstlisting, minted).
- Skip math segments ($...$, $$...$$, \[ ... \]).
- Skip LaTeX commands and their immediate brace arguments (e.g. \cmd{arg}).
- Skip LaTeX comments (lines starting with %).

This is heuristic and may need manual review after running.
"""

from pathlib import Path
import argparse
import sys

PROTECTED_ENVS = {"verbatim", "Verbatim", "lstlisting", "minted"}


def find_matching_brace(text, start):
    # start is the index of '{'
    i = start
    if text[i] != "{":
        raise ValueError("find_matching_brace must start at a '{'")
    depth = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        elif c == "\\":
            # skip escaped char (e.g. \{ or \\)
            i += 1
        i += 1
    return -1


def find_env_end(text, env, start_idx):
    # find corresponding \end{env} starting at or after start_idx
    idx = start_idx
    n = len(text)
    while True:
        idx = text.find("\\end{", idx)
        if idx == -1:
            return -1
        brace_open = idx + len("\\end")
        if brace_open < n and text[brace_open] == "{":
            m = find_matching_brace(text, brace_open)
            if m != -1:
                name = text[brace_open + 1 : m]
                if name.strip() == env:
                    return m + 1
            idx = brace_open + 1
        else:
            idx += 1


def wrap_ascii_runs(text):
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        # comments: copy rest of line as-is
        if c == "%":
            j = text.find("\n", i)
            if j == -1:
                out.append(text[i:])
                break
            out.append(text[i : j + 1])
            i = j + 1
            continue

        # math: $$ ... $$
        if text.startswith("$$", i):
            j = text.find("$$", i + 2)
            if j == -1:
                out.append(text[i:])
                break
            out.append(text[i : j + 2])
            i = j + 2
            continue
        # display math \[ ... \]
        if text.startswith("\\[", i):
            j = text.find("\\]", i + 2)
            if j == -1:
                out.append(text[i:])
                break
            out.append(text[i : j + 2])
            i = j + 2
            continue
        # inline math $ ... $
        if c == "$":
            j = i + 1
            while j < n:
                if text[j] == "$" and text[j - 1] != "\\":
                    break
                j += 1
            if j >= n:
                out.append(text[i:])
                break
            out.append(text[i : j + 1])
            i = j + 1
            continue

        # begin environment
        if text.startswith("\\begin{", i):
            # find env name
            brace_pos = i + len("\\begin")
            if brace_pos < n and text[brace_pos] == "{":
                m = find_matching_brace(text, brace_pos)
                if m == -1:
                    out.append(text[i:])
                    break
                env_name = text[brace_pos + 1 : m]
                if env_name.strip() in PROTECTED_ENVS:
                    endpos = find_env_end(text, env_name.strip(), m + 1)
                    if endpos == -1:
                        out.append(text[i:])
                        break
                    out.append(text[i:endpos])
                    i = endpos
                    continue
                else:
                    # copy \begin{env} and continue
                    out.append(text[i : m + 1])
                    i = m + 1
                    continue
        # backslash-starting commands
        if c == "\\":
            # special case for \\[ and commands without letters
            if text.startswith("\\[", i):
                # already handled above but just in case
                j = text.find("\\]", i + 2)
                if j == -1:
                    out.append(text[i:])
                    break
                out.append(text[i : j + 2])
                i = j + 2
                continue
            # copy backslash
            j = i + 1
            out.append("\\")
            # copy letters of the command name
            while j < n and text[j].isalpha():
                out.append(text[j])
                j += 1
            # if immediate brace argument, copy entire {...} without wrapping
            if j < n and text[j] == "{":
                m = find_matching_brace(text, j)
                if m == -1:
                    out.append(text[j:])
                    break
                out.append(text[j : m + 1])
                i = m + 1
                continue
            i = j
            continue

        # Regular character: if ASCII printable, collect a run
        if ord(c) < 128 and c != "\n":
            j = i
            while (
                j < n
                and ord(text[j]) < 128
                and text[j] != "\\"
                and text[j] != "\n"
                and text[j] != "%"
            ):
                # also stop if we hit math start or begin
                if (
                    text.startswith("$$", j)
                    or text.startswith("\\[", j)
                    or text[j] == "$"
                    or text.startswith("\\begin{", j)
                ):
                    break
                j += 1
            run = text[i:j]
            # if run contains at least one ASCII letter, wrap it
            if any(("a" <= ch <= "z") or ("A" <= ch <= "Z") for ch in run):
                out.append("\\lr{")
                out.append(run)
                out.append("}")
            else:
                out.append(run)
            i = j
            continue

        # default: copy single char
        out.append(c)
        i += 1
    return "".join(out)


def process_file(path: Path, inplace=False):
    s = path.read_text(encoding="utf-8")
    new = wrap_ascii_runs(s)
    if new == s:
        print("No changes detected.")
        return
    if inplace:
        bak = path.with_suffix(path.suffix + ".bak")
        bak.write_text(s, encoding="utf-8")
        path.write_text(new, encoding="utf-8")
        print(f"Overwrote {path} (backup at {bak})")
    else:
        outp = path.with_name(path.stem + ".lr" + path.suffix)
        outp.write_text(new, encoding="utf-8")
        print(f"Wrote {outp}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Wrap ASCII English runs in \\lr{...} for Persian LaTeX files"
    )
    ap.add_argument("file", help="path to .tex file")
    ap.add_argument(
        "--inplace", action="store_true", help="overwrite the original (backup created)"
    )
    args = ap.parse_args()
    p = Path(args.file)
    if not p.exists():
        print("File not found:", p)
        sys.exit(2)
    process_file(p, inplace=args.inplace)




