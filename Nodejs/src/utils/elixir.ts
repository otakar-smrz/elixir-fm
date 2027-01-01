import { execFile } from "node:child_process";
import { ApiError } from "../v1/errors/index.ts";
import { unpretty, type Mode, type Tree } from "./unpretty.ts";

const limit = 4; // executables running at once
let running = 0;

/** Runs the executable without a shell, the text goes to its standard input. */
const run = (mode: Mode, text: string): Promise<string> =>
  new Promise((resolve, reject) => {
    const child = execFile("elixir", [mode], { timeout: 30_000, maxBuffer: 2 ** 26 }, (error, stdout) =>
      error ? reject(error) : resolve(stdout),
    );

    child.stdin?.on("error", () => {}); // reported above
    child.stdin?.end(text + "\n");
  });

export const elixir = async (mode: Mode, text: unknown): Promise<Tree[]> => {
  if (typeof text !== "string" || !text.trim()) throw new ApiError(400, "Query parameter text is required");
  if (/[^\u{0}-\u{FFFF}]/u.test(text)) throw new ApiError(400, "Characters above U+FFFF, such as emoji, are not supported");
  if (running >= limit) throw new ApiError(503, "Too many requests at once");

  running++;
  try {
    return unpretty(await run(mode, text), mode);
  } finally {
    running--;
  }
};
