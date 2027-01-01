import { createServer } from 'node:http';
import express from 'express';
import cors from 'cors';
import swagger from 'swagger-ui-express';
import { config } from './config.mjs';
import { openDatabase } from './database.mjs';
import { allow, errors, logRequest } from './middleware.mjs';
import { openapi } from './openapi.mjs';
import { productRepository } from './products/repository.mjs';
import { productService } from './products/service.mjs';
import { productRoutes } from './products/routes.mjs';
import { ApiError } from './responses.mjs';

export function makeServer(settings = config) {
  const app = express();
  const name = '__APP_NAME__';
  app.disable('x-powered-by');
  app.use(logRequest);
  app.use(cors({
    origin: settings.origins.includes('*') ? '*' : settings.origins,
    preflightContinue: true
  }));
  app.use(express.json({ limit: settings.bodyLimit, strict: false }));
  app.use(express.raw({ type: () => true, limit: settings.bodyLimit }));
  app.use((req, res, next) => {
    if (Buffer.isBuffer(req.body) && req.body.length) return next(new ApiError(415, 'Unsupported media type'));
    next();
  });
  app.route('/').get((req, res) => res.json({ service: name, version: 1 })).all(allow('GET, HEAD, OPTIONS'));
  app.route('/health').get((req, res) => res.json({ status: 'ok' })).all(allow('GET, HEAD, OPTIONS'));

  app.use('/app', express.static('public/app'));

  const spec = openapi(name);
  app.get('/openapi.json', (req, res) => res.json(spec));
  app.use('/docs', swagger.serveFiles(spec), swagger.setup(spec));

  const db = openDatabase(settings.database);
  app.use('/api/v1/products', productRoutes(productService(productRepository(db))));
  app.use((req, res, next) => next(new ApiError(404, 'Not found')));
  app.use(errors);
  return createServer(app).once('close', () => db.close());
}
