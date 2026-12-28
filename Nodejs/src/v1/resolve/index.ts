import type { RequestHandler } from "express";
import { elixir } from "../../utils/elixir.ts";

export const resolve: RequestHandler = async (req, res) => {
  const result = await elixir("resolve", req.query.text);

  res.json({ status: 200, result });
};
