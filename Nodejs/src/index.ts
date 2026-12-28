import express from "express";
import { getApiMap } from "./v1/apiMap.ts";
import { handleErrors, handleMethod, handleNotFound } from "./v1/errors/index.ts";
import { lookup } from "./v1/lookup/index.ts";
import { resolve } from "./v1/resolve/index.ts";
import { root } from "./v1/root/index.ts";

const app = express();
const host = process.env.HOST ?? "127.0.0.1";
const port = Number(process.env.PORT ?? 3030);

app.disable("x-powered-by");

app.route("/api/v1").get(getApiMap).all(handleMethod);
app.route("/api/v1/lookup").get(lookup).all(handleMethod);
app.route("/api/v1/resolve").get(resolve).all(handleMethod);
app.route("/api/v1/root").get(root).all(handleMethod);

app.use(handleNotFound);
app.use(handleErrors);

app.listen(port, host, () => {
  console.log(`ElixirFM API server running on ${host}:${port}`);
});
