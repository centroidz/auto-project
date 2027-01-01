import { ZodError } from 'zod';
import { ApiError } from './responses.mjs';

export function logRequest(req, res, next) {
  const start = performance.now();
  res.on('finish', () => console.info(JSON.stringify({
    method: req.method, path: req.originalUrl.split('?')[0], status: res.statusCode,
    ms: Math.round(performance.now() - start)
  })));
  next();
}

export function allow(methods) {
  return (req, res, next) => {
    res.set('Allow', methods);
    if (req.method === 'OPTIONS') return res.status(204).end();
    next(new ApiError(405, 'Method not allowed'));
  };
}

export function errors(error, req, res, next) {
  if (res.headersSent) return next(error);
  if (error instanceof ZodError) {
    const fields = Object.create(null);
    for (const issue of error.issues) {
      const key = issue.path[0] ?? 'request';
      (fields[key] ??= []).push(issue.message);
    }
    error = new ApiError(422, 'Validation failed', fields);
  } else if (error.type === 'entity.too.large') {
    error = new ApiError(413, 'Request body too large');
  } else if (error.status === 400 || error.status === 415) {
    error = new ApiError(error.status, error.status === 400 ? 'Malformed request' : 'Unsupported media type');
  } else if (!(error instanceof ApiError)) {
    console.error(error);
    error = new ApiError(500, 'Internal server error');
  }
  res.status(error.status).json({ success: false, message: error.message, errors: error.errors });
}
