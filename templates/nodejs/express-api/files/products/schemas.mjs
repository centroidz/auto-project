import { z } from 'zod';
import { sortColumns } from './model.mjs';

const price = z.number().min(0).max(999999999.99).multipleOf(0.01);
export const fields = z.strictObject({
  name: z.string().trim().min(1).max(120).regex(/^[^\u0000]+$/),
  description: z.string().max(2000).regex(/^[^\u0000]*$/),
  price,
  quantity: z.int().min(0).max(2147483647)
});
export const create = fields.extend({ description: fields.shape.description.default('') });
export const patch = fields.partial().refine(data => Object.keys(data).length, 'Supply at least one field');
export const id = z.string().regex(/^[1-9]\d*$/).pipe(z.coerce.number().int().positive());
const filterPrice = z.string().regex(/^\d+(\.\d{1,2})?$/).pipe(z.coerce.number().pipe(price));
export const query = z.strictObject({
  page: id.pipe(z.number().max(1000000)).default(1),
  limit: id.pipe(z.number().max(100)).default(20),
  search: z.string().trim().min(1).max(120).optional(),
  min_price: filterPrice.optional(),
  max_price: filterPrice.optional(),
  in_stock: z.enum(['true', 'false']).optional(),
  sort: z.enum(Object.keys(sortColumns)).default('id'),
  order: z.enum(['asc', 'desc']).default('asc')
}).refine(q => (q.min_price ?? 0) <= (q.max_price ?? Infinity),
  { path: ['max_price'], message: 'Must be at least min_price' });
