#!/usr/bin/env python3
"""
Sanitize LaTeX file produced by LR-wrapping scripts by removing \lr{} in
sensitive places that break LaTeX: table preambles, command arguments (\hr, \ref, \label, etc.).

Usage:
  python3 scripts/fix_lr_artifacts.py path/to/report_per_fixed.tex

Writes output to the same directory with suffix .fixed.tex
"""
import re
import sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: fix_lr_artifacts.py FILE.tex")
    sys.exit(2)

p = Path(sys.argv[1])
if not p.exists():
    print("File not found:", p)
    sys.exit(2)

s = p.read_text(encoding="utf-8")
orig = s

# 1) Remove \lr{} inside tabular/array/longtable/.. column preambles
s = re.sub(
    r"(\\begin\{(?:tabular|array|tabularx|longtable|tabular\*)\})\{\s*\\lr\{([^}]*)\}\s*\}",
    lambda m: f"{m.group(1)}{{{m.group(2)}}}",
    s,
)
# also handle cases where \lr wraps the whole preamble including braces like \begin{tabular}{\lr{llll}}
s = re.sub(
    r"\\begin\{(tabular|array|tabularx|longtable|tabular\*)\}\{\s*\\lr\{([^}]*)\}\s*\}",
    lambda m: f"\\begin{{{m.group(1)}}}{{{m.group(2)}}}",
    s,
)

# 2) Remove \lr{} when it's the immediate argument of certain commands: \hr, \ref, \label, \caption, \texttt, \textbf, \includegraphics (arg), \cite, \url
cmds = [
    r"hr",
    r"ref",
    r"label",
    r"caption",
    r"texttt",
    r"textbf",
    r"includegraphics",
    r"cite",
    r"url",
    r"label",
]
for cmd in cmds:
    # pattern: \cmd{\lr{...}} -> \cmd{...}
    pattern = r"(\\" + cmd + r")\{\s*\\lr\{([^}]*)\}\s*\}"
    repl = r"\\1{\2}"
    s = re.sub(pattern, repl, s)

# 3) Remove \lr wrappers inside command names in \ref-like constructs: e.g. \ref{\lr{fig}:\lr{throughput}} -> \ref{fig:throughput}
# Replace \lr{...} inside braces by its inner content when appearing inside any {...} where it would be part of a key
s = re.sub(r"\{\s*\\lr\{([^}]*)\}\s*:\s*\\lr\{([^}]*)\}\s*\}", r"{\1:\2}", s)
# General fallback: within braces used by \ref, \label, \input, etc. remove any \lr{...}
s = re.sub(
    r"(\\(?:ref|label|input|include)\{)([^}]*)\}",
    lambda m: m.group(1) + re.sub(r"\\lr\{([^}]*)\}", r"\1", m.group(2)) + "}",
    s,
)

# 4) Remove \lr wrapping of short tokens that might appear in macros (like \lr{Probe} inside \hr)
s = re.sub(r"\\lr\{([^}]*)\}", r"\1", s)

# Note: final blanket removal in (4) is aggressive; it's okay for a review pass but
# if you prefer to be conservative, comment out (4) and use the earlier targeted rules.

out = p.with_name(p.stem + ".fixed" + p.suffix)
out.write_text(s, encoding="utf-8")
print("Wrote:", out)

# quick diff hint if changed
if s == orig:
    print("No changes made")
else:
    print("Made changes — please review the fixed file before compiling")




