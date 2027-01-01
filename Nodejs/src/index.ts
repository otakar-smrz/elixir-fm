import express from "express";
import { getApiMap } from "./v1/apiMap.ts";
import { handleErrors, handleMethod, handleNotFound } from "./v1/errors/index.ts";
import { mode } from "./v1/mode/index.ts";
import { root } from "./v1/root/index.ts";

const app = express();
const host = process.env.HOST ?? "127.0.0.1";
const port = Number(process.env.PORT ?? 3030);

app.disable("x-powered-by");

// "/v1" is optional, it was in the first version
app.route("/api{/v1}").get(getApiMap).all(handleMethod);
app.route("/api{/v1}/resolve").get(mode("resolve")).all(handleMethod);
app.route("/api{/v1}/inflect").get(mode("inflect")).all(handleMethod);
app.route("/api{/v1}/derive").get(mode("derive")).all(handleMethod);
app.route("/api{/v1}/lookup").get(mode("lookup")).all(handleMethod);
app.route("/api{/v1}/merge").get(mode("merge")).all(handleMethod);
app.route("/api{/v1}/root").get(root).all(handleMethod);

app.use(handleNotFound);
app.use(handleErrors);

app.listen(port, host, () => {
  console.log(`ElixirFM API server running on ${host}:${port}`);
});
