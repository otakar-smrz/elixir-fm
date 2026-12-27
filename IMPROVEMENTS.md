# Possible improvements

The implementation corresponds to the published thesis and papers, so none of this has been done. The build replays the
examples of `README.ipynb` and `Perl/ElixirFM/README.ipynb` and requires the published output, so a change of behaviour
does not go unnoticed. It should be deliberate and released under a new version.

## Node.js API (to be reworked, not part of the image)

1. **Command injection.** `Nodejs/src/v1/*/index.ts` puts the query into a shell command, and `sanitize` lets `$(...)`
   and backquotes through. Use `execFile` or `spawn` with the query on standard input. Do not expose the API before that.
2. After an error of `elixir` no response is sent, so the client waits until it gives up.
3. Its Dockerfiles use Node.js 14 and `haskell:8`, both without security updates, and expose port 3000 while the server
   listens on 3030.

## Web interface

4. Yamli, the fonts, the Twitter buttons and the SourceForge logo are loaded from other sites, mostly over plain
   `http://`. Browsers block such scripts and styles on an HTTPS page, and the rest tells third parties about the visitors.
   Host the fonts locally and drop what no longer operates.
5. Every request starts `elixir` anew, once or twice, which takes about half a second for a lookup. A resident process
   would be faster.
6. A JSON interface could be built on `elixir` and `ElixirFM::unpretty`, replacing the Node.js one.
7. The notation buttons should have tooltips, but `-labelattributes` is used in a way that prints `HASH(0x...)` into
   the page instead.

## Libraries

8. The Python interface works with Python 2 only.
9. `OverlappingInstances` is deprecated in GHC. Per-instance pragmas would replace it.
10. `wl-pprint` is unmaintained, hence the copy in `Haskell/wl-pprint` (version 1.2.1 from Hackage, BSD licence).
   `prettyprinter` is its successor.
