import { existsSync } from 'node:fs';
import { z } from 'zod';

if (existsSync('.env')) process.loadEnvFile();
const positiveInt = z.coerce.number().int().positive();
export const config = {
  database: process.env.DATABASE_PATH || 'data/products.sqlite',
  origins: (process.env.CORS_ORIGINS ?? 'http://localhost:5173').split(',').map(s => s.trim()).filter(Boolean),
  bodyLimit: positiveInt.parse(process.env.BODY_LIMIT_BYTES ?? 65536),
  port: positiveInt.max(65535).parse(process.env.PORT ?? 3000),
  host: process.env.HOST || '127.0.0.1'
};
