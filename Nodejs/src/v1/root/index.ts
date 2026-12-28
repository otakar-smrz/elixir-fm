import type { RequestHandler } from "express";
import { elixir } from "../../utils/elixir.ts";
import type { Tree } from "../../utils/unpretty.ts";

/** The first item of a list is its label, the rest are its branches. */
const branches = (tree: Tree): Tree[] => tree.slice(1) as Tree[];

export const root: RequestHandler = async (req, res) => {
  const lines = await elixir("lookup", req.query.text);

  const roots = lines
    .flatMap((words) => words as Tree[])
    .flatMap(branches) // nests
    .flatMap(branches) // entries
    .flatMap(branches) // tags
    .flatMap(branches) // forms, whose columns are form, root, ...
    .map(([, root]) => JSON.parse(root as string) as string);

  res.json({ status: 200, result: [...new Set(roots)] });
};
