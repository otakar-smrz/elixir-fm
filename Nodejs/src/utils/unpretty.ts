/** Nested lists, the same as those of `unpretty` in Python/ElixirFM. */
export type Tree = (string | Tree)[];

/** The number of columns that branch. The rest of the columns are values of the last branch. */
const depths = { resolve: 2, inflect: 2, derive: 2, lookup: 4, merge: 1 };

export type Mode = keyof typeof depths;

/** Blocks end with an empty line. An extra empty line, which ends a line of the text, gives an empty list. */
const blocks = (data: string): string[] => {
  const parts = data.split(/(?<=\n)\n|^\n/);

  return parts.at(-1) === "" ? parts.slice(0, -1) : parts;
};

/** An empty column means that the row continues in the branch above it. */
const groups = (rows: string[][], depth: number): Tree => {
  const tree: Tree = [];

  for (const row of rows) {
    const edge = row.slice(0, depth);
    let place = tree;

    while (edge.length > 0 && !edge[0].trim()) {
      edge.shift();
      place = place.at(-1) as Tree;
    }

    place.push(edge.reduceRight<Tree>((node, label) => [label, node], row.slice(depth)));
  }

  return tree;
};

export const unpretty = (data: string, mode: Mode): Tree[] =>
  blocks(data).map((block) => {
    const rows = block.split("\n").filter((row) => row.trim());

    return groups(rows.map((row) => row.split("\t")), depths[mode]);
  });
