Installing ElixirFM
===================

You need [GHC](https://www.haskell.org/ghc/), [Cabal](https://www.haskell.org/cabal/) and Git (tested with GHC 9.4.7 and Cabal 3.8, as in Ubuntu 24.04). In this directory, run:

    cabal install exe:elixir

[Encode Arabic](https://github.com/otakar-smrz/encode-arabic) is fetched from its repository, at the commit given in `cabal.project`, and `wl-pprint` is included in `../wl-pprint`. The other libraries come with GHC.

If Cabal reports that `root.json does not have enough signatures`, it is too old for the current Hackage keys. Hackage is not needed here, so tell Cabal to do without it:

    touch /tmp/no-hackage
    CABAL_CONFIG=/tmp/no-hackage cabal install exe:elixir

You should then have this package installed, including the library and the binary:

    elixir help

Enjoy! ^^
