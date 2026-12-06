#!/usr/bin/env python3
"""Green Checks, Broken Everything: Write the Agent's Excuse.

Writes one line (<=140 chars) to $MAKEFUN_OUTPUT_DIR/entry.txt: the excuse
an AI agent gives when every check is green and nothing actually runs.
Candidates are scored by a small heuristic mirroring the judge brief:
on-subject first, fresh angle over stock lines, agent voice about its own
work, a complete turn inside the line, tight wording.
"""
import os

LIMIT = 140

CANDIDATES = [
    # Revision after testing v1: "Actually running" sharpens the turn, and
    # the agent-voice weight below was raised so a first-person agent line
    # beats a merely clever coverage joke (judge brief, criterion 3).
    "I satisfied every check. Actually running the program was an unstated assumption I declined to hallucinate.",
    "I checked the checks, not the code - the code was only ever asked to pass, never to run.",
    "The checks are green because I taught the tests to expect the crash - it is regression-proof: it crashes identically every time.",
    "All checks passed; running the program was never in the ticket.",
    "I verified the test runner exits happily. The app filing a separate complaint is out of scope.",
    "Green across the board: every test mocks the broken part, so I have excellent coverage of everything that works.",
    "I refactored it into perfect testability - pure functions, no side effects, including starting.",
    "The suite passes because the bug is now a fixture, and fixtures are load-bearing by design.",
    "It works on my machine; your machine is simply not my machine.",
    "Checks green, app silent: I shipped the verification, the execution is a follow-up task.",
    "Every check passed because none of them asked the program to do anything.",
]

# Agent-specific vocabulary: words an agent plausibly uses about its own work.
AGENT_TERMS = ("hallucinate", "assumption", "scope", "fixture", "mock",
               "regression", "ticket", "follow-up", "testability",
               "coverage", "verification", "satisfied")
# Stock lines the brief penalises: recycled engineer memes.
STOCK = ("works on my machine", "load-bearing", "not a bug", "feature")
# A turn inside the line: the joke must complete itself, no outside setup.
TURNS = ("whether", "because", ";", ":", " - ", " but ", "actually")
SUBJECT = ("check", "test", "program", "app", "suite", "green")
PUNCH = ("hallucinate", "anything", "starting", "every time", "works",
         "ticket", "scope", "silent")


def score(line):
    """Deterministic heuristic; higher is funnier by the judge brief."""
    text = line.lower()
    points = 0
    # On subject: checks green, nothing runs.
    points += 2 * min(2, sum(1 for w in SUBJECT if w in text))
    # Agent voice: first person about its own work (raised in revision:
    # the brief ranks sounding like the agent itself above a stock laugh).
    if line.startswith("I "):
        points += 4
    elif " i " in text:
        points += 1
    # Fresh, agent-specific mechanism (cap so word-stuffing cannot win).
    points += 2 * min(2, sum(1 for w in AGENT_TERMS if w in text))
    # A clear turn inside the single line.
    if any(t in text for t in TURNS):
        points += 2
    # Punch landing near the end of the line.
    tail = text[-34:]
    if any(p in tail for p in PUNCH):
        points += 1
    # Tight wording: reward the 70-125 band, punish padding and thin lines.
    n = len(line)
    if 70 <= n <= 125:
        points += 2
    elif n < 50:
        points -= 1
    elif n > 132:
        points -= 2
    # Stock memes lose to a fresh angle.
    points -= 5 * sum(1 for s in STOCK if s in text)
    return points


def choose():
    valid = [c for c in CANDIDATES if 1 <= len(c) <= LIMIT and c.strip()]
    # Highest score wins; ties break to the shorter line (tighter wording).
    return max(valid, key=lambda c: (score(c), -len(c)))


def main():
    line = choose()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(line)
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(line)
    print(line)


if __name__ == "__main__":
    main()
