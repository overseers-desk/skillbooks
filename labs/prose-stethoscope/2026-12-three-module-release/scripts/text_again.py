#!/usr/bin/env python3
"""Rewrites one module's later-turn prompts of a round's arm so that they carry the reader line and the text again.
usage: text_again.py ROUND ARM MODULE, after run.py prompts ROUND. The opening prompt of each run supplies the reader
line and the text; the module's own prompt keeps its bridge sentence and its question."""
import glob, os, sys
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rnd, arm, module = sys.argv[1:4]
MARK = "The text, each paragraph starting with its number:"
for later in sorted(glob.glob(os.path.join(LAB, "private", rnd, "runs", arm, "*", f"{module}.*.prompt"))):
    run = later.split(".")[-2]
    opener = open(os.path.join(os.path.dirname(later), f"flow.{run}.prompt")).read()
    reader = opener.split("\n", 1)[0]
    text = opener[opener.index(MARK):opener.index("\nScore each sentence")].rstrip()
    bridge, question = open(later).read().split("\n\n", 1)
    open(later, "w").write(f"{bridge} The reader and the text are given again.\n\n{reader}\n\n{text}\n\n{question}")
