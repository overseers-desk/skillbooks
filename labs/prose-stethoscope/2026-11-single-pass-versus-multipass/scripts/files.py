#!/usr/bin/env python3
"""Write a material's prompt files for readers the session launches, and print the paths to launch.
usage: files.py <material.json> <folder> <separate|multi-turn> [runs]
separate writes each module's prompt as the skill's script does. multi-turn writes a run's files through the
skill's own builder, the modules in the material's order. A reply already beside a file is removed."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "prose-stethoscope"))
import arrange, stethoscope

material, folder, arrangement = json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2]), sys.argv[3]
prompts = [(n, v["prompt"]) for n, v in material["modules"].items()]
os.makedirs(folder, exist_ok=True)
for run in range(1, int(sys.argv[4]) + 1 if len(sys.argv) > 4 else 2):
    if arrangement == "multi-turn":
        files = stethoscope.turns(prompts, arrange.parts(prompts[0][1])["text"], folder, run)
    else:
        files = [(os.path.join(folder, f"{n}.{run}.prompt"), p) for n, p in prompts]
    for path, body in files:
        open(path, "w").write(body + "\n")
        reply = os.path.splitext(path)[0] + ".reply"
        if os.path.exists(reply):
            os.remove(reply)
        if path.endswith(".prompt"):
            print(path)
