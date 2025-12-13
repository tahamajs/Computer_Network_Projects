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

    # Regex breakdown:
    # (?<!\\)      : Negative lookbehind. Ensure the match is NOT preceded by a backslash.
    # \b           : Word boundary (start of word).
    # [A-Za-z]     : Must start with an English letter.
    # [A-Za-z0-9\s,.'"-]+ : Match subsequent English chars, numbers, spaces, punctuation.
    # \b           : Word boundary (end of word).
    pattern = r"(?<!\\)\b([A-Za-z][A-Za-z0-9\s,.'\"-]*)\b"

    def replacement_logic(match):
        text = match.group(1).strip()

        # 1. Check if the text is in our ignore list (LaTeX commands)
        if text.lower() in IGNORE_LIST:
            return match.group(0)  # Return original text unchanged

        # 2. Check if text is just a number or empty
        if text.isdigit() or not text:
            return match.group(0)

        # 3. If it looks like legitimate English text, wrap it
        return f"\\lr{{{match.group(0)}}}"

    # Apply the regex substitution
    new_content = re.sub(pattern, replacement_logic, content)

    # Save the file
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Success! Processed file saved to: {output_file}")


# Run the function
try:
    process_latex_file(file_path, output_path)
except FileNotFoundError:
    print(f"Error: Could not find the file at {file_path}")
