import { z } from 'zod';
import { create, fields, patch } from './products/schemas.mjs';
import { sortColumns } from './products/model.mjs';

const input = { name: 'Notebook', description: 'A5', price: 12.5, quantity: 3 };
const time = '2026-01-01T00:00:00.000Z';
const item = { id: 1, ...input, created_at: time, updated_at: time };
const base = '/api/v1/products';
const json = (schema, example) => ({ 'application/json': { schema, example } });
const response = (description, schema, example) => ({ description, content: json(schema, example) });
const errorMessages = {
  400: 'Malformed request', 404: 'Product not found', 405: 'Method not allowed',
  409: 'Product name already exists', 413: 'Request body too large',
  415: 'Unsupported media type', 422: 'Validation failed', 500: 'Internal server error'
};

function errors(...codes) {
  return Object.fromEntries([405, 500, ...codes].map(code => {
    const message = errorMessages[code];
    const errors = code === 422 ? { request: ['Invalid value'] } : {};
    return [code, response(message, { $ref: '#/components/schemas/Error' }, { success: false, message, errors })];
  }));
}

const single = message => response(message, { $ref: '#/components/schemas/Result' },
  { success: true, message, data: item });

function write(summary, schema, example, status = 200) {
  const message = status === 201 ? 'Product created successfully' : 'Product updated successfully';
  const body = z.toJSONSchema(schema, { io: 'input' });
  if (schema === patch) body.minProperties = 1;
  return {
    summary, requestBody: { required: true, content: json(body, example) },
    responses: { [status]: single(message), ...errors(400, 409, 413, 415, 422, ...(status === 200 ? [404] : [])) }
  };
}

function info(example) {
  return {
    get: { responses: { 200: response('OK', { type: 'object' }, example), ...errors() } },
    head: head(), options: options()
  };
}

function head(...codes) {
  const responses = { 200: { description: 'GET headers without a body' } };
  for (const code of [405, 500, ...codes]) responses[code] = { description: errorMessages[code] };
  return { responses };
}

function options() {
  return { responses: { 204: { description: 'Supported methods', headers: { Allow: { schema: { type: 'string' } } } } } };
}

const money = { type: 'number', minimum: 0, maximum: 999999999.99, multipleOf: 0.01 };
const filters = {
  page: { type: 'integer', minimum: 1, maximum: 1000000, default: 1 },
  limit: { type: 'integer', minimum: 1, maximum: 100, default: 20 },
  search: { type: 'string', minLength: 1, maxLength: 120 },
  min_price: money, max_price: money, in_stock: { type: 'boolean' },
  sort: { type: 'string', enum: Object.keys(sortColumns), default: 'id' },
  order: { type: 'string', enum: ['asc', 'desc'], default: 'asc' }
};
const parameters = Object.entries(filters).map(([name, schema]) => ({ in: 'query', name, schema }));

export function openapi(title) {
  const timestamp = z.string().datetime();
  const product = fields.extend({ id: z.int().positive(), created_at: timestamp, updated_at: timestamp });
  const result = z.object({ success: z.literal(true), message: z.string(), data: product });
  const pagination = z.object({ page: z.int(), limit: z.int(), total: z.int(), pages: z.int() });
  const collection = result.extend({ data: z.array(product), pagination });
  const error = z.object({ success: z.literal(false), message: z.string(), errors: z.record(z.string(), z.array(z.string())) });
  return {
    openapi: '3.1.0', info: { title, version: '1.0.0' },
    components: { schemas: { Result: z.toJSONSchema(result), Error: z.toJSONSchema(error) } },
    paths: {
      '/': info({ service: title, version: 1 }), '/health': info({ status: 'ok' }),
      [base]: {
        get: {
          summary: 'List products by price range, stock and text', parameters,
          responses: {
            200: response('Products', z.toJSONSchema(collection), {
              success: true, message: 'Products retrieved successfully', data: [item],
              pagination: { page: 1, limit: 20, total: 1, pages: 1 }
            }), ...errors(422)
          }
        },
        post: write('Create a product', create, input, 201),
        head: { ...head(422), parameters }, options: options()
      },
      [base + '/{id}']: {
        parameters: [{ in: 'path', name: 'id', required: true, schema: { type: 'integer', minimum: 1, maximum: Number.MAX_SAFE_INTEGER } }],
        get: { responses: { 200: single('Product retrieved successfully'), ...errors(404, 422) } },
        put: write('Replace all four fields', fields, input),
        patch: write('Update one or more fields', patch, { quantity: 3 }),
        delete: { responses: { 204: { description: 'Deleted' }, ...errors(404, 422) } },
        head: head(404, 422), options: options()
      }
    }
  };
}
