export function product(row) {
  if (!row) return null;
  const { price_cents, ...fields } = row;
  return { ...fields, price: price_cents / 100 };
}

export const sortColumns = {
  id: 'id', name: 'name', price: 'price_cents', quantity: 'quantity',
  created_at: 'created_at', updated_at: 'updated_at'
};

export const cents = price => Math.round(price * 100);
