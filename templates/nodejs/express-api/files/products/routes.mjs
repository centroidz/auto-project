import { Router } from 'express';
import { allow } from '../middleware.mjs';
import { success } from '../responses.mjs';
import * as schemas from './schemas.mjs';

export function productRoutes(service) {
  const router = Router();
  router.route('/')
    .get((req, res) => {
      const { items, pagination } = service.list(schemas.query.parse(req.query));
      res.json(success('Products retrieved successfully', items, pagination));
    })
    .post((req, res) => {
      const item = service.create(schemas.create.parse(req.body));
      res.location(req.baseUrl + '/' + item.id).status(201).json(success('Product created successfully', item));
    })
    .all(allow('GET, HEAD, POST, OPTIONS'));

  const update = schema => (req, res) => {
    const item = service.update(schemas.id.parse(req.params.id), schema.parse(req.body));
    res.json(success('Product updated successfully', item));
  };
  router.route('/:id')
    .get((req, res) => {
      const item = service.get(schemas.id.parse(req.params.id));
      res.json(success('Product retrieved successfully', item));
    })
    .put(update(schemas.fields))
    .patch(update(schemas.patch))
    .delete((req, res) => {
      service.remove(schemas.id.parse(req.params.id));
      res.status(204).end();
    })
    .all(allow('GET, HEAD, PUT, PATCH, DELETE, OPTIONS'));
  return router;
}
