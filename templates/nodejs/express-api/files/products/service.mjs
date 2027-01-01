import { ApiError } from '../responses.mjs';

function required(result) {
  if (!result) throw new ApiError(404, 'Product not found');
  return result;
}

export function productService(repository) {
  return {
    get: id => required(repository.find(id)),
    create: fields => repository.insert(fields),
    update: (id, fields) => required(repository.update(id, fields)),
    remove: id => required(repository.remove(id)),
    list(query) {
      const { page, limit } = query;
      const { items, total } = repository.list(query);
      return { items, pagination: { page, limit, total, pages: Math.ceil(total / limit) } };
    }
  };
}
