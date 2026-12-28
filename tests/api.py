#!/usr/bin/env python3
"""Tests the REST APIs against the outputs published in the notebook, and against each other.

usage: PYTHONPATH=Python/ElixirFM tests/api.py README.ipynb http://127.0.0.1:8082/elixir/{perl,python,nodejs}
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

from ElixirFM import unpretty

notebook, *variants = sys.argv[1:]

def get(base, path, method="GET"):
    request = urllib.request.Request(base + "/api" + path, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)

def query(route, text):
    return "/" + route + "?text=" + urllib.parse.quote(text)

def success(result):
    return 200, {"status": 200, "result": result}

def failure(status, reason):
    return status, {"status": status, "reason": reason}

def check(name, expected, actual):
    if actual != expected:
        sys.exit(f"{name}\nexpected: {json.dumps(expected, ensure_ascii=False)[:2000]}\nactual:   {json.dumps(actual, ensure_ascii=False)[:2000]}")

# published examples without options and other commands, one of which is the multi-line text below
published = {}
for cell in json.load(open(notebook, encoding="utf-8"))["cells"]:
    script = "".join(cell["source"])
    for mode in "resolve", "inflect", "derive", "lookup":
        prefix = f"%%sh\nelixir {mode}\n"
        if script.startswith(prefix):
            published[mode, script[len(prefix):]] = "".join(cell["outputs"][0]["text"])

# الإعلان العالمي لحقوق الإنسان, the Universal Declaration of Human Rights, United Nations, 1948, article 1 in two lines
udhr = ("\nيولد جميع الناس أحراراً متساوين في الكرامة والحقوق، وقد وهبوا"
        "\nعقلاً وضميراً وعليهم أن يعامل بعضهم بعضاً بروح الإخاء.")
tree = unpretty(published["resolve", udhr], "resolve")
words = [[word[0] for word in block] for block in tree]
check("each line ends with an empty list", [[]] + [[word] for word in
      "يولد جميع الناس أحراراً متساوين في الكرامة والحقوق ، وقد وهبوا".split()] + [[]] + [[word] for word in
      "عقلاً وضميراً وعليهم أن يعامل بعضهم بعضاً بروح الإخاء .".split()] + [[]], words)
check("a reading of two tokens stays together",
      ["wa-al-.huqUqu", ["C---------", "wa", "_____", '"wa"', "_____", "wa", "(1612,1)", '["and"]'],
                        ["N------S1D", "al-.huqUqu", 'al >| FuCUL |<< "u"', '".h q q"', "FuCUL", ".huqUq", "(840,2)",
                         '["be correct","be right"]']], tree[words.index(["والحقوق"])][0][1])

# أعطني الناي وغن, Give me the flute and sing, verses from المواكب, The Processions, by جبران خليل جبران, Gibran Khalil Gibran, 1919
gibran = """هل فرشت العشب ليلاً
وتلحفت الفضا
زاهداً في ما سيأتي
ناسياً ما قد مضى

أعطني الناي وغن
وانس داءً ودواء
إنما الناس سطور
كتبت لكن بماء"""

for base in variants:
    for attempt in range(50):
        try:
            get(base, "")
            break
        except (OSError, ValueError):
            time.sleep(0.2)
    for (mode, text), output in published.items():
        check(f"{base} {mode} {text}", success(unpretty(output, mode)), get(base, query(mode, text)))
    result = get(base, query("resolve", gibran))[1]["result"]
    check(f"{base} lines and paragraphs", gibran, "\n".join(
          " ".join(line.split()) for line in " ".join(block[0][0] if block else "\n" for block in result).split("\n")[:-1]))
    check(f"{base} words not resolved", [[["الفضا", []]]], [block for block in result if block and block[0][1:] == [[]]])
    # the poetic form has no final hamza and is not in the lexicon, the usual form is
    words = get(base, query("resolve", gibran.replace("الفضا", "الفضاء")))[1]["result"]
    check(f"{base} all words resolved", [], [block for block in words if block and block[0][1:] == [[]]])
    check(f"{base} the usual form", [["al-fa.dA'u", '["space","cosmos","open country"]'],
                                     ["al-fa.dA'i", '["space","cosmos","open country"]'],
                                     ["al-fa.dA'a", '["space","cosmos","open country"]']],
          [[form, token[-1]] for block in words if block and block[0][0] == "الفضاء" for form, token in block[0][1:]])
    check(f"{base} merge", success([[['al >| FiCAL |<< "u"', ['""', "al-FiCALu", "al|-FiCAL-|u"],
                                                            ['"k t b"', "al-kitAbu", "al|-kitAb-|u"]]]]),
          get(base, query("merge", 'al >| FiCAL |<< "u" "" "k t b"')))
    check(f"{base} root", success(["k t b"]), get(base, query("root", "كتاب")))
    for path in "", "/lookup", "/lookup?text=", "/resolve?text=%20%0A", "/root", "/nothing", "/lookup/book", "/lookup?text=%00":
        check(f"{base} {path}", get(variants[0], path), get(base, path))
    check(f"{base} overview", ["derive", "inflect", "lookup", "merge", "resolve", "root"], sorted(get(base, "/")[1]["api"]))
    old = get(base, "/v1/lookup?text=book")
    check(f"{base} /v1, only in Node.js", get(base, "/lookup?text=book") if "nodejs" in base or ":3030" in base else failure(404, "Not Found"), old)
    check(f"{base} no text", failure(400, "Query parameter text is required"), get(base, "/lookup"))
    check(f"{base} emoji", failure(400, "Characters above U+FFFF, such as emoji, are not supported"), get(base, query("resolve", "\U0001F600")))
    check(f"{base} no route", failure(404, "Not Found"), get(base, "/nothing"))
    check(f"{base} POST", failure(405, "Method Not Allowed"), get(base, "/lookup?text=book", "POST"))

# whatever the text is, the results are the same, and nothing is run by a shell
texts = ("xyzzy", "book xyzzy", "<b>book</b>", ":::: book", "a\tb", "(1224,[1,5])\n(1224,1)", '"school"', "a\r\nb", "\\", "'\"",
             "$(id)", "`id`", "; id", "| id", "--help", "%s %d", "&amp;", "ا" * 60, "كَتَبَ الوَلَدُ", "a\n\n\nb", "train ( of a garment )", "many",
         "(1224,1) VP-A---S--\n(1224,[1,5]) VC-----D--", "(1224,1) [VA]--P------ N---------", "(1224,1) --help", "(1224,1) nonsense",
         'FaCaL |<< "a" "k t b" "d r s"\n\nFACI |< "uN" "d r y"', 'FaCaL |<<', 'FaCaL "k')
queries = [(route, text) for text in texts for route in ("resolve", "inflect", "derive", "lookup", "merge", "root")]
with ThreadPoolExecutor(3) as pool:
    results = pool.map(lambda q: [get(base, query(*q)) for base in variants], queries)
    for (route, text), answers in zip(queries, results):
        check(f"{route} {text!r}", 200, answers[0][0])
        for base, answer in zip(variants, answers):
            check(f"{base} {route} {text!r}, compared with {variants[0]}", answers[0], answer)

print(f"api: {len(variants)} variants give the {len(published)} published examples and agree on other texts")
