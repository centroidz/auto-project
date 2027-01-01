import { cents, product, sortColumns } from './model.mjs';
import { ApiError } from '../responses.mjs';

function write(statement, ...values) {
  try {
    return product(statement.get(...values));
  } catch (error) {
    if (error.errcode === 2067) throw new ApiError(409, 'Product name already exists');
    throw error;
  }
}

export function productRepository(db) {
  return {
    find(id) {
      return product(db.prepare('SELECT * FROM products WHERE id = ?').get(id));
    },
    insert({ name, description, price, quantity }) {
      return write(db.prepare(`INSERT INTO products (name, description, price_cents, quantity)
        VALUES (?, ?, ?, ?) RETURNING *`), name, description, cents(price), quantity);
    },
    update(id, { name, description, price, quantity }) {
      return write(db.prepare(`UPDATE products SET name = coalesce(?, name),
        description = coalesce(?, description), price_cents = coalesce(?, price_cents),
        quantity = coalesce(?, quantity), updated_at = strftime('%Y-%m-%dT%H:%M:%fZ','now')
        WHERE id = ? RETURNING *`), name ?? null, description ?? null,
      price === undefined ? null : cents(price), quantity ?? null, id);
    },
    remove(id) {
      return db.prepare('DELETE FROM products WHERE id = ?').run(id).changes;
    },
    list({ search, min_price, max_price, in_stock, sort, order, page, limit }) {
      const filters = [];
      const values = [];
      if (search) {
        filters.push('(instr(lower(name), lower(?)) OR instr(lower(description), lower(?)))');
        values.push(search, search);
      }
      if (min_price !== undefined) {
        filters.push('price_cents >= ?');
        values.push(cents(min_price));
      }
      if (max_price !== undefined) {
        filters.push('price_cents <= ?');
        values.push(cents(max_price));
      }
      if (in_stock) filters.push(in_stock === 'true' ? 'quantity > 0' : 'quantity = 0');
      const where = filters.length ? ' WHERE ' + filters.join(' AND ') : '';
      const ordering = sortColumns[sort] + (order === 'desc' ? ' DESC' : ' ASC');
      const { total } = db.prepare('SELECT count(*) AS total FROM products' + where).get(...values);
      const rows = db.prepare(`SELECT * FROM products${where} ORDER BY ${ordering}, id LIMIT ? OFFSET ?`)
        .all(...values, limit, (page - 1) * limit);
      return { items: rows.map(product), total };
    }
  };
}
