# Possible improvements

The implementation corresponds to the published thesis and papers, so none of this has been done. The build replays the
examples of `README.ipynb` and `Perl/ElixirFM/README.ipynb` and requires the published output, so a change of behaviour
does not go unnoticed. It should be deliberate and released under a new version.

## REST API

1. The API exists in Perl, Python, and Node.js, for comparison, see [API.md](API.md). Keep one. To remove a variant, delete
   its code, its service in `deploy/compose.yaml`, and its lines in `deploy/Dockerfile`, `deploy/apache.conf` and `tests/api.sh`.
2. `inflect` and `derive` are not offered yet. They would need parameters for the tags next to the text.

## Web interface

3. Yamli, the fonts, the Twitter buttons and the SourceForge logo are loaded from other sites, mostly over plain
   `http://`. Browsers block such scripts and styles on an HTTPS page, and the rest tells third parties about the visitors.
   Host the fonts locally and drop what no longer operates.
4. Every request starts `elixir` anew, once or twice, which takes about half a second for a lookup. A resident process
   would be faster.
5. The notation buttons should have tooltips, but `-labelattributes` is used in a way that prints `HASH(0x...)` into
   the page instead.

## Libraries

6. `OverlappingInstances` is deprecated in GHC. Per-instance pragmas would replace it.
7. `wl-pprint` is unmaintained, hence the copy in `Haskell/wl-pprint` (version 1.2.1 from Hackage, BSD licence).
   `prettyprinter` is its successor.
