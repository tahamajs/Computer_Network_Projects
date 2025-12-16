import re
import os

# Configuration
INPUT_FILE = "02_Assignments/CA_phase1/report/report_per.tex"
OUTPUT_FILE = "02_Assignments/CA_phase1/report/report_per_lr.tex"


class LatexLrWrapper:
    def __init__(self):
        self.placeholders = {}
        self.counter = 0

    def _mask(self, match):
        """Replaces the match with a unique placeholder."""
        key = f"__MASK_{self.counter}__"
        self.placeholders[key] = match.group(0)
        self.counter += 1
        return key

    def _unmask(self, text):
        """Restores the placeholders to their original content."""
        # We loop because placeholders might be nested if we were doing complex parsing,
        # though here we do a flat pass. Looping ensures safety.
        for key, value in reversed(self.placeholders.items()):
            text = text.replace(key, value)
        return text

    def process(self, text):
        # 1. MASKING SENSITIVE AREAS
        # We must mask these so we don't accidentally wrap commands or paths in \lr{}

        # Mask Comments (%)
        text = re.sub(r"%.*?$", self._mask, text, flags=re.MULTILINE)

        # Mask Math mode ($...$ and \[...\])
        text = re.sub(r"\$.*?\$", self._mask, text)
        text = re.sub(r"\\\[.*?\\\]", self._mask, text)

        # Mask specific commands where arguments should NOT be wrapped
        # e.g., \includegraphics{path}, \label{key}, \ref{key}, \usepackage{name}
        protected_cmds = [
            r"documentclass",
            r"usepackage",
            r"input",
            r"include",
            r"includegraphics",
            r"label",
            r"ref",
            r"cite",
            r"url",
            r"href",
            r"newcommand",
            r"setlength",
            r"geometry",
        ]
        # Matches \command{...} or \command[...]{...}
        for cmd in protected_cmds:
            pattern = r"\\" + cmd + r"(?:\[.*?\])?\{.*?\}"
            text = re.sub(pattern, self._mask, text, flags=re.DOTALL)

        # Mask LaTeX environments that are code or raw text
        text = re.sub(
            r"\\begin\{verbatim\}.*?\\end\{verbatim\}",
            self._mask,
            text,
            flags=re.DOTALL,
        )
        text = re.sub(
            r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}",
            self._mask,
            text,
            flags=re.DOTALL,
        )

        # Mask generic LaTeX commands (e.g., \section, \textbf, \item)
        # We mask the command name itself, but NOT the content inside {} if it's a text command
        # This regex matches \word
        text = re.sub(r"\\[a-zA-Z@]+", self._mask, text)

        # 2. WRAPPING ENGLISH TEXT
        # Look for sequences of English letters, numbers, and punctuation.
        # Must contain at least one letter to be considered "English text" (avoids wrapping just "123" or ".")

        def wrap_lr(match):
            content = match.group(0)
            # Filter: If it's just whitespace or just numbers/symbols without letters, skip
            if not re.search(r"[a-zA-Z]", content):
                return content

            # Trim whitespace for cleaner wrapping
            stripped = content.strip()
            if not stripped:
                return content

            # Preserve leading/trailing spaces
            leading = content[: content.find(stripped)]
            trailing = content[content.find(stripped) + len(stripped) :]

            return f"{leading}\\lr{{{stripped}}}{trailing}"

        # Regex explanation:
        # [a-zA-Z0-9\.,\-\(\)\s:;'"/]+ : Matches English chars, numbers, common punctuation, and spaces
        # We apply this to the text that remains after masking.
        text = re.sub(r'[a-zA-Z0-9\.,\-\(\)\s:;\'"/\?]+', wrap_lr, text)

        # 3. UNMASKING
        text = self._unmask(text)

        return text


def main():
    infile = INPUT_FILE
    if not os.path.exists(infile):
        print(f"Error: File not found at {infile}")
        # Try looking in current directory just in case
        alt_path = "report_per.tex"
        if os.path.exists(alt_path):
            print(f"Found file in current directory: {alt_path}")
            infile = alt_path
        else:
            return

    print(f"Processing {infile}...")

    with open(infile, "r", encoding="utf-8") as f:
        content = f.read()

    wrapper = LatexLrWrapper()
    new_content = wrapper.process(content)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Done! Saved as {OUTPUT_FILE}")


if __name__ == "__main__":
    main()




