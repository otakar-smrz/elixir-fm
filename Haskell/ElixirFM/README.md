Installing ElixirFM
===================

You need [GHC](https://www.haskell.org/ghc/), [Cabal](https://www.haskell.org/cabal/) and Git (tested with GHC 9.4.7 and Cabal 3.8, as in Ubuntu 24.04). In this directory, run:

    cabal update
    cabal install exe:elixir-fm exe:elixir

`elixir` is a short name for `elixir-fm`, used in the notebooks and by the Perl and Python interfaces. It is also the name of the [Elixir](https://elixir-lang.org) programming language. If you use both, install only `exe:elixir-fm`, or see to the order in your `PATH`.

[Encode Arabic](https://github.com/otakar-smrz/encode-arabic) is fetched from its repository, at the release given in `cabal.project`, and `wl-pprint` is included in `../wl-pprint`. It needs [optparse-applicative](https://hackage.haskell.org/package/optparse-applicative) for its executables. The other libraries come with GHC.

If `cabal update` reports that `root.json does not have enough signatures`, your Cabal is too old for the current Hackage keys. On Ubuntu, you can do without Hackage:

    sudo apt install git ghc cabal-install libghc-mtl-dev libghc-optparse-applicative-dev
    touch /tmp/no-hackage
    CABAL_CONFIG=/tmp/no-hackage cabal install exe:elixir-fm exe:elixir

You should then have this package installed, including the library and the binary:

    elixir-fm help

Enjoy! ^^
