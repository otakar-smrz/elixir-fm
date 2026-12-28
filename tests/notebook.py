#!/usr/bin/env python3
"""Replays the shell and Perl examples of the given notebooks and compares them with the published outputs."""
import difflib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

SKIP = ("which ", "$PATH",                                      # depend on the author's machine
        "elixir version", "elixir 'version'", "elixir help")    # metadata, which is kept up to date

cells = []
for notebook in sys.argv[1:]:
    for cell in json.load(open(notebook, encoding="utf-8"))["cells"]:
        magic, _, script = "".join(cell["source"]).partition("\n")
        command = {"%%sh": "bash", "%%perl": "perl"}.get(magic.strip())
        if cell["cell_type"] == "code" and command and not any(word in script for word in SKIP):
            cells.append((command, script, "".join("".join(o.get("text", "")) for o in cell["outputs"]
                                                    if o.get("name") != "stderr")))

def replay(cell):
    # as in IPython, commands read the rest of the script from standard input
    return subprocess.run([cell[0]], input=cell[1].encode(), stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=300).stdout.decode()

def layout(script, text):
    # 'expand' counts bytes on Linux and characters on macOS, so its padding is not compared
    return re.sub(" +", " ", text) if "expand" in script else text

failed = 0
with ThreadPoolExecutor(os.cpu_count()) as pool:
    for (_, script, expected), actual in zip(cells, pool.map(replay, cells)):
        expected, actual = layout(script, expected), layout(script, actual)
        if actual.rstrip("\n") != expected.rstrip("\n"):
            failed += 1
            print("DIFFERS:", script)
            sys.stdout.writelines(difflib.unified_diff(expected.splitlines(1), actual.splitlines(1), "published", "actual"))
print(f"notebooks: {len(cells) - failed} of {len(cells)} published examples reproduced")
sys.exit(bool(failed))
