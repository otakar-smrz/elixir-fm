import type { ErrorRequestHandler, RequestHandler } from "express";

/** An error to be reported to the client, unlike any other error. */
export class ApiError extends Error {
  status: number;

  constructor(status: number, reason: string) {
    super(reason);
    this.status = status;
  }
}

export const handleNotFound: RequestHandler = () => {
  throw new ApiError(404, "Not Found");
};

export const handleMethod: RequestHandler = () => {
  throw new ApiError(405, "Method Not Allowed");
};

export const handleErrors: ErrorRequestHandler = (error, req, res, next) => {
  const known = error instanceof ApiError;
  const status = known ? error.status : 500;

  if (!known) console.error(error);

  res.status(status).json({ status, reason: known ? error.message : "ElixirFM has failed" });
};
