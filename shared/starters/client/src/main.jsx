import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { backend } from '../backend.js';
import { request } from './api';
import './style.css';

function Editor({ product, busy, onSave, onCancel }) {
  function submit(event) {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    onSave({ ...fields, price: Number(fields.price), quantity: Number(fields.quantity) });
  }

  return <form onSubmit={submit}>
    <h2>{product.id ? 'Edit product' : 'New product'}</h2>
    <label>Name<input name="name" required maxLength="120" defaultValue={product.name} autoFocus /></label>
    <label>Description<textarea name="description" maxLength="2000" defaultValue={product.description} /></label>
    <div className="pair">
      <label>Price<input type="number" name="price" min="0" max="999999999.99" step="0.01" required defaultValue={product.price} /></label>
      <label>Quantity<input type="number" name="quantity" min="0" max="2147483647" required defaultValue={product.quantity} /></label>
    </div>
    <div className="actions">
      <button disabled={busy} className="primary">Save product</button>
      <button type="button" disabled={busy} onClick={onCancel}>Cancel</button>
    </div>
  </form>;
}

function Inventory() {
  const [result, setResult] = useState(null);
  const [product, setProduct] = useState(null);
  const [page, setPage] = useState(1);
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    setResult(null);
    setError('');
    request('?limit=10&page=' + page, 'GET', undefined, controller.signal)
      .then(data => {
        if (controller.signal.aborted) return;
        if (!data.data.length && page > 1) setPage(page - 1);
        else setResult(data);
      })
      .catch(e => { if (!controller.signal.aborted) setError(e.message); });
    return () => controller.abort();
  }, [page, revision]);

  async function change(method, id, fields) {
    setBusy(true);
    setError('');
    try {
      await request(id ? '/' + id : '', method, fields);
      setProduct(null);
      if (method === 'POST') setPage(Math.floor(result.pagination.total / 10) + 1);
      setRevision(value => value + 1);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return <main>
    <div className="brand"><span>__APP_NAME__</span> <small>React + {backend}</small></div>
    <header>
      <h1>Inventory</h1>
      {!product && <button className="primary" disabled={busy || !result} onClick={() => setProduct({})}>+ New product</button>}
    </header>
    {error && <p role="alert">{error}</p>}
    {product ? <Editor product={product} busy={busy} onCancel={() => { setProduct(null); setError(''); }}
      onSave={fields => change(product.id ? 'PUT' : 'POST', product.id, fields)} /> :
      !result ? <p>{error ? <button onClick={() => setRevision(revision + 1)}>Retry</button> : 'Loading…'}</p> :
      <>
        {!result.data.length && <div className="empty"><h2>No products yet</h2><p>Add a product to start tracking stock.</p></div>}
        {result.data.map(item => <article key={item.id}>
          <div><strong>{item.name}</strong><p>{item.description}</p></div>
          <span>{Number(item.price).toFixed(2)} each</span>
          <span className={item.quantity ? 'stock' : 'out'}>{item.quantity} in stock</span>
          <div className="actions">
            <button disabled={busy} onClick={() => setProduct(item)}>Edit</button>
            <button disabled={busy} onClick={() => {
              if (window.confirm('Delete ' + item.name + '?')) change('DELETE', item.id);
            }}>Delete</button>
          </div>
        </article>)}
        {result.pagination.pages > 1 && <footer>
          <button disabled={busy || page === 1} onClick={() => setPage(page - 1)}>Previous</button>
          Page {page} of {result.pagination.pages}
          <button disabled={busy || page >= result.pagination.pages} onClick={() => setPage(page + 1)}>Next</button>
        </footer>}
      </>}
  </main>;
}

createRoot(document.getElementById('root')).render(<Inventory />);
