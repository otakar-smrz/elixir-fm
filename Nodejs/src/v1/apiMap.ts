import type { RequestHandler } from "express";

const route = (name: string, desc: string) => ({
  [name]: { desc, routes: { GET: `/api/v1/${name}?text=` } },
});

export const getApiMap: RequestHandler = (req, res) => {
  res.json({
    "api/v1": {
      ...route("lookup", "Look up the words in the lexicon"),
      ...route("resolve", "Analyze the words of the text"),
      ...route("root", "List the roots of the words found by lookup"),
    },
  });
};
