# REST API

ElixirFM answers on the web with the same trees as `unpretty` in [Python](Python/ElixirFM/README.ipynb). There are three variants with the same results, only under different prefixes. They are here to be compared, and one of them may be kept in the end.

| Variant | Address | Code |
|---|---|---|
| Perl | `/elixir/perl/api` | [API.pm](Perl/ElixirFM/lib/ElixirFM/API.pm), next to the web pages and like them started on request |
| Python | `/elixir/python/api` | [api.py](Python/ElixirFM/ElixirFM/api.py), with [FastAPI](https://fastapi.tiangolo.com), also describes itself in `openapi.json` |
| Node.js | `/elixir/nodejs/api` | [Nodejs](Nodejs), with [Express](https://expressjs.com), by Tomas Hartman |

## Requests

All are `GET` requests, with the text in the parameter `text`:

| Address | Result |
|---|---|
| `/` | the list of these addresses |
| `/resolve?text=` | the analyses of the words of the text |
| `/inflect?text=` | the inflected forms of the entries, such as `(1224,1) VC-----D--` |
| `/derive?text=` | the words derived from the entries, such as `(1224,1) [VA]--P------ N---------` |
| `/lookup?text=` | the entries of the lexicon, by word, root, translation, or number |
| `/merge?text=` | the forms made of templates and roots, such as `FaCaL \|<< "a" "k t b" "d r s"` |
| `/root?text=` | only the roots of the entries found by `lookup` |

    curl -G http://127.0.0.1:8082/elixir/perl/api/resolve --data-urlencode "text=أهلاً وسهلاً"

The text is what `elixir` reads, so it can have several lines. In `inflect` and `derive`, each line has an entry, or several like `(1224,[1,5])`, and then the tags. Without any tags, it gives all forms. The options of the executable, such as `--fuzzy`, and the notations `tex` and `tim` are not available, nor are the modes `lexicon` and `compose`, which dump the data.

A result comes with the status 200, and a problem with the status 400, 404, 405, 500, or 503 if there are too many requests at once:

    {"status": 200, "result": [...]}
    {"status": 400, "reason": "Query parameter text is required"}

The address limits the text to about 8,000 characters after encoding, which is some 1,300 Arabic letters. Characters above U+FFFF, such as emoji, are not supported.

## Results are trees of lists

The values are those that `elixir` prints, in the same order and unchanged. The first item of a list is the label of a branch, and the other items are what belongs to it. The names below are only for explanation, choose your own:

    resolve     [ [word, [form, [tag, form, structure, root, pattern, citation, entry, meaning], ...], ...] ]
    inflect     [ [entry, [tag, [form, root, pattern], ...], ...] ]
    derive      [ [entry, [tag, [class, citation, root, pattern], ...], ...] ]
    lookup      [ [word, [nest, [entry, [tag, [form, root, pattern, meaning, classes], ...], ...], ...], ...] ]
    merge       [ [template, [root, merged, twined], ...] ]
    root        [ root, ... ]

For instance, the word `والحقوق` has readings of two tokens. They stay together under their form, here shortened to the first reading:

```json
[["والحقوق",
  ["wa-al-.huqUqu",
   ["C---------", "wa", "_____", "\"wa\"", "_____", "wa", "(1612,1)", "[\"and\"]"],
   ["N------S1D", "al-.huqUqu", "al >| FuCUL |<< \"u\"", "\".h q q\"", "FuCUL", ".huqUq", "(840,2)", "[\"be correct\",\"be right\"]"]]]]
```

In `lookup`, the inflected forms of an entry, such as its plural, have tags of their own, and no meaning and classes. The entry `kitAb` in the results for `book`:

```json
["(5156,[31,34])",
 ["(5156,31)",
  ["N---------", ["kitAb", "\"k t b\"", "FiCAL", "[\"book\"]", "[]"]],
  ["-------P--", ["kutub", "\"k t b\"", "FuCuL"]]],
 ["(5156,34)",
  ["A---------", ["kutubIy", "\"k t b\"", "FuCuL |< Iy", "[\"book - related\"]", "[]"]]]]
```

In `resolve`, the result has one item for each word, and an empty list at the end of each line of the text. In this way, the lines can be told apart:

```json
[[["اقرأ", ...]], [["الدرس", ...]], [], [["كتاب", ...]], []]
```

An empty line gives another empty list. So one empty list is a line break within a paragraph, and two in a row separate paragraphs.

A word that is not resolved has an empty list in place of its forms, such as `["الفضا", []]`. This is a poetic form, while the usual `الفضاء` with the final hamza is resolved.

In Python, for example:

```py
import json, urllib.parse, urllib.request

url = "http://127.0.0.1:8082/elixir/perl/api/resolve?text=" + urllib.parse.quote("اقرأ الدرس")

for words in json.load(urllib.request.urlopen(url))["result"]:
    for word, *forms in words:
        for form, *tokens in filter(None, forms):       # none if not resolved
            for tag, *values in tokens:
                print(word, form, tag, values[-1], sep="\t")
```

[tests/api.py](tests/api.py) requires that all variants give the examples published in the [notebook](README.ipynb), and that they agree on many other texts.

## Texts in the examples and tests

- الإعلان العالمي لحقوق الإنسان, the Universal Declaration of Human Rights, United Nations, 1948. Article 1 is in the [notebook](README.ipynb) and in the tests, as an example of several lines.
- أعطني الناي وغن, Give me the flute and sing, from المواكب, The Processions, by جبران خليل جبران, Gibran Khalil Gibran, New York, 1919. Two groups of its verses are in the tests, as an example of paragraphs.
