# ElixirFM API in Node.js

Created by Tomas Hartman with the intent to provide ElixirFM's functionality via REST API. It serves the modes of the executable and the list of `root`s as described in [API.md](../API.md). The container of ElixirFM includes it, see [INSTALL.md](../INSTALL.md).

To run it on its own, you need [Node.js](https://nodejs.org) 22.18 or later, which runs TypeScript directly, and the `elixir` executable, see [Haskell/ElixirFM](../Haskell/ElixirFM):

```sh
npm ci          # installs packages
npm start       # runs the server on http://127.0.0.1:3030/api
npm run watch   # the same, restarts after changes
npm run check   # checks the types
```

Here the addresses can also start with `/api/v1`, as in the first version.

The variables `HOST` and `PORT` change the address.
