import type { RequestHandler } from "express";
import { elixir } from "../../utils/elixir.ts";
import type { Mode } from "../../utils/unpretty.ts";

/** The result of the given mode of the executable. */
export const mode = (name: Mode): RequestHandler => async (req, res) => {
  const result = await elixir(name, req.query.text);

  res.json({ status: 200, result });
};
