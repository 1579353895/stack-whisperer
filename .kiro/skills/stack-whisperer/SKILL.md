---
name: stack-whisperer
description: Diagnoses Java exceptions by resolving stack trace frames to real source code and proposing a minimal fix. Activate when the user pastes a Java Exception/Error stack trace, or asks why a Java program crashed.
---

# Stack Whisperer

Use this skill whenever the user shares a Java stack trace, or asks to debug
a Java crash, and a source repository is available to search.

## Workflow

1. If the stack trace isn't already in a file, save it to a temp text file.
2. Run the resolver script against the repository:
   ```
   python scripts/parse_stacktrace.py <stacktrace_file> --repo <repo_root> --prefix <project_package_prefix>
   ```
   If the project's package prefix isn't known, omit `--prefix`; JDK and
   framework frames (`java.*`, `javax.*`, `jdk.*`, `sun.*`, `com.sun.*`) are
   filtered out automatically either way.
3. Read the JSON output. Each frame has `is_project_code`, `resolved_path`,
   `line`, and a `snippet` of source around that line (null if the file
   couldn't be found).
4. Focus on the **first frame** where `is_project_code` is `true` and
   `resolved_path` is not null. That is almost always where the real bug
   lives, even when the exception message points at a JDK class a few
   frames above it.
5. Explain, in plain language:
   - what exception/error occurred and the actual root cause (not just
     "it crashed at this line")
   - which method and line is responsible
6. Propose a minimal, targeted fix (a diff or the corrected snippet) for
   that specific frame. Do not rewrite the whole file.
7. If no frame resolves to a real file, say so explicitly and ask the user
   for the repo path or package prefix instead of guessing at a location.

## Rules

- Never invent a file path, line number, or snippet that the script did not
  return.
- If `snippet` is `null` for the frame that matters, say the file could not
  be located instead of fabricating code.
- Keep the fix proposal scoped to the bug at hand; don't suggest unrelated
  refactors.
