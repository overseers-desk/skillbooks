# HIRE

HIRE writes a CV, and the written answers that travel with it, for one candidate and one post already judged worth answering. Whoever runs it starts the agents that write, read and judge, one step at a time. The batch reads the candidate’s record from Git and can keep applications in a working directory of the candidate’s choice.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `python3` | program | the pipeline's program, in every run | depends |
| a command-line YAML tool | program | whoever writes the candidate file | depends |
| `pandoc`, `typst` | program | `bin/examine.py finish`, where the document holds Typst markup | depends |
| prose-stethoscope | skill | the sentence readers | depends |
| `claude`, signed in | program | `bin/batch.py`: relay, judges and readers, and the writer where no other is named | depends |
| `codex`, signed in | program | `bin/batch.py`, where a Codex model is named as the writer | suggests |

## Starting a run

Whoever runs HIRE reads `methodology/hire.md`, which gives the jobs and their order. `methodology/states.html` draws a run as the states it passes through.
