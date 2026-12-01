# StackWhisperer 🎃

A small Kiro skill that turns a Java stack trace into a located bug and a
suggested fix. Built for [Kiroween 2026](https://kiroween.devpost.com/).

## What it does

Paste a Java exception's stack trace. StackWhisperer resolves every frame
back to a real file and line in your repository, filters out JDK/framework
noise, and hands the agent (Kiro) just enough source context to explain the
real root cause and propose a minimal fix.

## How it works

1. `scripts/parse_stacktrace.py` parses `at pkg.Class.method(File.java:NN)`
   frames, marks JDK/framework frames as non-project code, and resolves the
   rest to real files in the repo (matching by filename, then by package
   path when multiple files share a name), pulling a few lines of source
   around the target line.
2. `.kiro/skills/stack-whisperer/SKILL.md` teaches the Kiro agent how to run
   that script and how to reason about the output: focus on the first
   project-owned, resolved frame, explain the real cause, and propose a
   targeted fix instead of guessing.

## Try it yourself

```bash
cd demo-project
javac -d out $(find src -name '*.java')
java -cp out com.kiroween.demo.Main > ../examples/sample-stacktrace.txt 2>&1
cd ..
python scripts/parse_stacktrace.py examples/sample-stacktrace.txt \
    --repo demo-project --prefix com.kiroween.demo
```

`demo-project` ships with one intentional bug: `OrderService.placeOrder`
auto-unboxes a `null` `Integer` into an `int` when an unknown item is
ordered, throwing a `NullPointerException` instead of a clear error.

Then ask Kiro (with the `stack-whisperer` skill active): *"Here's a stack
trace from my demo project, what's wrong?"*

## Project layout

```
scripts/parse_stacktrace.py          stack trace resolver (the core logic)
.kiro/skills/stack-whisperer/SKILL.md the Kiro skill definition
demo-project/                        tiny Java project with one real bug
examples/sample-stacktrace.txt       a real stack trace captured from it
```

## Built with

Java, Python, Kiro, regex, Markdown

## Status

Built for Kiroween 2026 in a few days, deliberately small in scope: one
script, one skill, one demo bug.
