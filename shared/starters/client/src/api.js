const endpoint = '/api/v1/products';

export async function request(path, method = 'GET', fields, signal) {
  const headers = { Accept: 'application/json' };
  if (fields) headers['Content-Type'] = 'application/json';
  const response = await fetch(endpoint + path, {
    method, headers, body: JSON.stringify(fields), signal
  });
  if (response.status === 204) return;
  const result = await response.json();
  if (!response.ok) {
    const errors = Object.values(result.errors ?? {}).flat();
    throw new Error(errors.join(' ') || result.message || 'Request failed');
  }
  return result;
}
