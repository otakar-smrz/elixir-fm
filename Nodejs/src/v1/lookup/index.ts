import type { RequestHandler } from "express";
import { elixir } from "../../utils/elixir.ts";

export const lookup: RequestHandler = async (req, res) => {
  const result = await elixir("lookup", req.query.text);

  res.json({ status: 200, result });
};
