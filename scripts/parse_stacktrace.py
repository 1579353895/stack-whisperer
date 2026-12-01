#!/usr/bin/env python3
"""Parse a Java stack trace and resolve each frame to real source in a repo.

Usage:
    python parse_stacktrace.py <stacktrace_file> --repo <repo_root> \
        [--prefix com.example] [--context 4]

Prints a JSON array of frames (same order as the stack trace, most recent
call first). Each frame has:
    qualified_class   fully qualified class name from the trace line
    method             method name
    file               source file name as printed in the trace
    line               line number as printed in the trace
    is_project_code    False for JDK/framework frames, True otherwise
    resolved_path      path to the matching file in --repo, or null
    snippet            a few lines of source around the target line, or null

Design notes:
    - JDK/framework frames (java.*, javax.*, jdk.*, sun.*, com.sun.*) are
      marked is_project_code=False and never resolved, since they aren't in
      the user's repo and resolving them would be noise.
    - A frame is only resolved if a file with the exact name exists under
      --repo. If multiple files share that name, the one whose parent
      directory matches the class's package path wins.
    - This script never guesses: if nothing matches, resolved_path/snippet
      stay null so the caller (the Kiro agent) can say so instead of
      inventing a location.
"""
import argparse
import json
import re
from pathlib import Path

# Matches lines like: "at com.example.Foo.bar(Foo.java:42)"
FRAME_RE = re.compile(r"at\s+([\w.$]+)\.([\w<>$]+)\(([\w.$]+):(\d+)\)")

JDK_PREFIXES = ("java.", "javax.", "jdk.", "sun.", "com.sun.")


def find_source_file(repo_root: Path, filename: str, qualified_class: str) -> Path | None:
    """Find the file in repo_root matching filename, preferring the one
    whose directory matches the class's package path."""
    package_path = qualified_class.rsplit(".", 1)[0].replace(".", "/")
    candidates = list(repo_root.rglob(filename))
    if not candidates:
        return None
    for candidate in candidates:
        parent = str(candidate.parent.as_posix())
        if parent.endswith(package_path):
            return candidate
    return candidates[0]


def read_snippet(path: Path, line: int, context: int) -> str:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = max(1, line - context)
    end = min(len(lines), line + context)
    rendered = []
    for n in range(start, end + 1):
        marker = ">>" if n == line else "  "
        rendered.append(f"{marker} {n:4d}: {lines[n - 1]}")
    return "\n".join(rendered)


def parse_frames(trace_text: str, repo_root: Path, prefix: str | None, context: int):
    frames = []
    for match in FRAME_RE.finditer(trace_text):
        qualified_class, method, filename, line_str = match.groups()
        line = int(line_str)
        is_jdk = qualified_class.startswith(JDK_PREFIXES)
        is_project = (not is_jdk) and (prefix is None or qualified_class.startswith(prefix))

        frame = {
            "qualified_class": qualified_class,
            "method": method,
            "file": filename,
            "line": line,
            "is_project_code": is_project,
            "resolved_path": None,
            "snippet": None,
        }

        if is_project:
            source = find_source_file(repo_root, filename, qualified_class)
            if source is not None:
                frame["resolved_path"] = source.relative_to(repo_root).as_posix()
                try:
                    frame["snippet"] = read_snippet(source, line, context)
                except OSError as exc:
                    frame["snippet"] = f"<could not read file: {exc}>"

        frames.append(frame)
    return frames


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace_file", help="Path to a text file containing the stack trace")
    parser.add_argument("--repo", default=".", help="Repository root to search for source files")
    parser.add_argument("--prefix", default=None, help="Only treat classes under this package prefix as project code")
    parser.add_argument("--context", type=int, default=4, help="Lines of source context around the target line")
    args = parser.parse_args()

    repo_root = Path(args.repo).resolve()
    trace_text = Path(args.trace_file).read_text(encoding="utf-8", errors="replace")

    frames = parse_frames(trace_text, repo_root, args.prefix, args.context)
    print(json.dumps(frames, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
