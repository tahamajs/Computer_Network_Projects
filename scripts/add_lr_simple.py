import re
import os

# --- Configuration ---
# The path to your file
file_path = r"02_Assignments/CA_phase1/report/report_per.tex"
# The output file (saves to a new file to be safe)
output_path = r"02_Assignments/CA_phase1/report/report_per_fixed.tex"

# A blacklist of words strictly NOT to wrap (LaTeX syntax/environments)
# Add to this list if you have custom environments or packages
IGNORE_LIST = {
    "abstract",
    "section",
    "subsection",
    "subsubsection",
    "paragraph",
    "subparagraph",
    "chapter",
    "part",
    "title",
    "author",
    "date",
    "maketitle",
    "begin",
    "end",
    "center",
    "flushleft",
    "flushright",
    "begin{itemize}",
    "end{itemize}",
    "begin{enumerate}",
    "end{enumerate}",
    "begin{tabular}",
    "end{tabular}",
    "begin{align}",
    "end{align}",
    "begin{minipage}",
    "end{minipage}",
    "begin{table}",
    "end{table}",
    "begin{figure}",
    "end{figure}",
    "begin{equation}",
    "end{equation}",
    "begin{align*}",
    "end{align*}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{verbatim}",
    "end{verbatim}",
    "begin{lstlisting}",
    "end{lstlisting}",
    "begin{minted}",
    "verbatim",
    "Verbatim",
    "minted",
    "thebibliography",
    "bibitem",
    "end{bibitem}",
    "tab" "tabular",
    "toprule",
    "midrule",
    "bottomrule",
    "begin{itemize}",
    "end{itemize}",
    "begin{enumerate}",
    "end{enumerate}",
    "begin{tabular}",
    "end{tabular}",
    "begin{align}",
    "end{align}",
    "begin{minipage}",
    "end{minipage}",
    "begin{table}",
    "end{table}",
    "begin{figure}",
    "end{figure}",
    "begin{equation}",
    "end{equation}",
    "begin{align*}",
    "tab",
    "tabu",
    "links",
    "end{align*}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "begin{bibitem}",
    "end{bibitem}",
    "end{minted}",
    "begin{Verbatim}",
    "end{Verbatim}",
    "begin{verbatim}",
    "end{verbatim}",
    "begin{thebibliography}",
    "end{thebibliography}",
    "end{align*部}",
    "begin{abstract}",
    "end{abstract}",
    "begin{itemize}",
    "end{itemize}",
    "begin{enumerate}",
    "begin{verbatim}",
    "end{verbatim}",
    "begin{lstlisting}",
    "end{lstlisting}",
    "begin{minted}",
    "end{minted}",
    "begin{Verbatim}",
    "end{Verbatim}",
    "begin{verbatim}",
    "end{verbatim}",
    "end{enumerate}",
    "begin{tabular}",
    "end{tabular}",
    "begin{align}",
    "end{align}",
    "begin{minipage}",
    "end{minipage}",
    "begin{table}",
    "end{table}",
    "begin{figure}",
    "end{figure}",
    "begin{equation}",
    "end{equation}",
    "begin{align*}",
    "end{align*}",
    "begin{align*部}",
    "end{align*部}",
    "begin{align*部}",
    "end{align*部}",
    "document",
    "itemize",
    "enumerate",
    "tabular",
    "center",
    "figure",
    "equation",
    "align",
    "minipage",
    "table",
    "ref",
    "label",
    "cite",
    "includegraphics",
    "caption",
    "section",
    "subsection",
    "usepackage",
    "documentclass",
    "input",
    "include",
    "geometry",
    "xepersian",
}


def process_latex_file(input_file, output_file):
    # Ensure the directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()

    # We'll mask sensitive regions (comments, math, environments, commands, existing \lr)
    placeholders = {}
    counter = 0

    def _mask(m):
        nonlocal counter
        key = f"__MASK_{counter}__"
        placeholders[key] = m.group(0)
        counter += 1
        return key

    # 1) Mask comments
    content_masked = re.sub(r"%.*?$", _mask, content, flags=re.MULTILINE)

    # 2) Mask existing \lr{...} to avoid double-wrapping
    content_masked = re.sub(r"\\lr\{.*?\}", _mask, content_masked, flags=re.DOTALL)

    # 3) Mask math modes: $$..$$, $..$, \[..\]
    content_masked = re.sub(r"\$\$.*?\$\$", _mask, content_masked, flags=re.DOTALL)
    content_masked = re.sub(r"\$.*?\$", _mask, content_masked, flags=re.DOTALL)
    content_masked = re.sub(r"\\\[.*?\\\]", _mask, content_masked, flags=re.DOTALL)

    # 4) Mask big environments that should remain untouched
    envs = [
        "verbatim",
        "Verbatim",
        "lstlisting",
        "minted",
        "tabular",
        "table",
        "figure",
        "align",
        "align*",
        "tikzpicture",
    ]
    for env in envs:
        # Mask \begin{env}[...]{...} ... \end{env} including optional arguments
        pattern = rf"\\begin\{{{env}\}}(?:\[[^\]]*\])?.*?\\end\{{{env}\}}"
        content_masked = re.sub(pattern, _mask, content_masked, flags=re.DOTALL)

    # Also specifically mask the column-specifier braces right after \\begin{tabular}{...}
    # to avoid wrapping column letters like l, c, r into \\lr{}
    content_masked = re.sub(r"\\begin\{tabular\}\{[^\}]*\}", _mask, content_masked)
    # Mask other environments that take a column-specifier/braced argument right after \\begin{...}
    content_masked = re.sub(r"\\begin\{array\}\{[^\}]*\}", _mask, content_masked)
    content_masked = re.sub(r"\\begin\{tabularx\}\{[^\}]*\}", _mask, content_masked)
    content_masked = re.sub(r"\\begin\{tabular\*\}\{[^\}]*\}", _mask, content_masked)
    content_masked = re.sub(r"\\begin\{longtable\}\{[^\}]*\}", _mask, content_masked)

    # 5) Mask common commands with brace arguments (e.g., \includegraphics{...}, \caption{...})
    protected_cmds = [
        "includegraphics",
        "caption",
        "label",
        "ref",
        "cite",
        "url",
        "href",
        "usepackage",
        "documentclass",
        "input",
        "include",
    ]
    for cmd in protected_cmds:
        pattern = rf"\\{cmd}(?:\[[^\]]*\])?\{{.*?\}}"
        content_masked = re.sub(pattern, _mask, content_masked, flags=re.DOTALL)

    # 6) Mask generic LaTeX commands (the command name itself) to avoid wrapping the backslash word
    content_masked = re.sub(r"\\[a-zA-Z@]+", _mask, content_masked)

    # Now wrap English runs in the remaining text
    # Pattern: sequences of ASCII letters, numbers, and common punctuation, must contain a letter
    pattern = re.compile(r"[A-Za-z0-9\.\,\-\(\)\:\;\'\"\/\?\s]+")

    def replacement_logic(m):
        s = m.group(0)
        if not re.search(r"[A-Za-z]", s):
            return s
        stripped = s.strip()
        if not stripped:
            return s
        leading = s[: s.find(stripped)]
        trailing = s[s.find(stripped) + len(stripped) :]
        return f"{leading}\\lr{{{stripped}}}{trailing}"

    new_masked = pattern.sub(replacement_logic, content_masked)

    # Unmask: replace placeholders with original content
    # reverse order to be safe
    for key in sorted(placeholders.keys(), reverse=True):
        new_masked = new_masked.replace(key, placeholders[key])

    # Save the file
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(new_masked)

    print(f"Success! Processed file saved to: {output_file}")


# Run the function
try:
    process_latex_file(file_path, output_path)
except FileNotFoundError:
    print(f"Error: Could not find the file at {file_path}")
