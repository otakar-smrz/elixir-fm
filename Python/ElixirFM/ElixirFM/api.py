#!/usr/bin/env python3

"""REST API to ElixirFM, see API.md. To start it: uvicorn ElixirFM.api:app"""

import json
import subprocess
import threading

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from ElixirFM import unpretty

ROUTES = {
    "resolve": "Analyze the words of the text",
    "inflect": "Inflect the entries of the lexicon",
    "derive": "Derive other words from the entries",
    "lookup": "Look up the words in the lexicon",
    "merge": "Merge templates with roots",
    "root": "List the roots of the words found by lookup",
    }

# at most this many executables run at once
slots = threading.BoundedSemaphore(4)

app = FastAPI(title="ElixirFM", docs_url=None, redoc_url=None, openapi_url="/api/v1/openapi.json",
              redirect_slashes=False)

def elixir(mode, text):
    if not text.strip():
        raise HTTPException(400, "Query parameter text is required")
    if max(text) > "\uFFFF":
        raise HTTPException(400, "Characters above U+FFFF, such as emoji, are not supported")
    if not slots.acquire(blocking=False):
        raise HTTPException(503, "Too many requests at once")
    try:
        data = subprocess.run(["elixir", mode], input=(text + "\n").encode("utf-8", "replace"),
                              stdout=subprocess.PIPE, timeout=30, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        raise HTTPException(500, "ElixirFM has failed")
    finally:
        slots.release()
    return unpretty(data, mode)

def success(result):
    return {"status": 200, "result": result}

@app.get("/api/v1")
@app.get("/api/v1/", include_in_schema=False)
def overview():
    return {"api/v1": {name: {"desc": desc, "routes": {"GET": "/api/v1/" + name + "?text="}}
                       for name, desc in ROUTES.items()}}

@app.get("/api/v1/resolve")
def resolve(text: str):
    return success(elixir("resolve", text))

@app.get("/api/v1/inflect")
def inflect(text: str):
    return success(elixir("inflect", text))

@app.get("/api/v1/derive")
def derive(text: str):
    return success(elixir("derive", text))

@app.get("/api/v1/lookup")
def lookup(text: str):
    return success(elixir("lookup", text))

@app.get("/api/v1/merge")
def merge(text: str):
    return success(elixir("merge", text))

@app.get("/api/v1/root")
def root(text: str):
    roots = [json.loads(node[1]) for line in elixir("lookup", text)
                                 for word in line
                                 for nest in word[1:]
                                 for entry in nest[1:]
                                 for tag in entry[1:]
                                 for node in tag[1:]]
    return success(list(dict.fromkeys(roots)))

@app.exception_handler(HTTPException)
def failure(request, error):
    return JSONResponse({"status": error.status_code, "reason": error.detail}, error.status_code, error.headers)

@app.exception_handler(Exception)
def unexpected(request, error):
    return failure(request, HTTPException(500, "ElixirFM has failed"))

@app.exception_handler(RequestValidationError)
def invalid(request, error):
    return failure(request, HTTPException(400, "Query parameter text is required"))
