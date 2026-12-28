# Python/ElixirFM

You can enjoy the Python interface to
[ElixirFM](http://github.com/otakar-smrz/elixir-fm/tree/master/Haskell/ElixirFM) from within
[IPython](http://ipython.org/) or [Jupyter Notebook](http://jupyter.org/):

## Installation

__Requirements:__ Python 3.9 or later, and the `elixir` executable

```sh
  # build
  pip install .
  
  # documentation
  jupyter notebook README.ipynb
```

This builds a python package and installs it to the current environment, so it can be
imported in your code.

## Example use

1. `touch test.py`
2. add the following to `test.py`

    ```py
    #!/usr/bin/env python3
    import ElixirFM as elixir

    print("\nlookup (unpretty):")
    lookup = elixir.lookup("أُخْرَوِيّ")
    print(elixir.unpretty(lookup, "lookup"))
    ```

3. `python3 ./test.py`

## REST API

[api.py](ElixirFM/api.py) offers the results on the web, see [API.md](../../API.md):

```sh
  pip install '.[api]'
  uvicorn ElixirFM.api:app          # http://127.0.0.1:8000/api/v1
```
