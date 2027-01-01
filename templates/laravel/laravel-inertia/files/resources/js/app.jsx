import { createInertiaApp, Link } from '@inertiajs/react';
import { createRoot } from 'react-dom/client';
import './style.css';

function Home({ project }) {
  return <main>
    <small>REACT / INERTIA</small>
    <h1>{project}</h1>
    <p>This project name came from a Laravel route.</p>
    <Link href="/about">About this stack →</Link>
  </main>;
}

function About({ version }) {
  return <main>
    <h1>Laravel {version}</h1>
    <p>Edit routes/web.php and resources/js/app.jsx to add a page.</p>
    <Link href="/">← Back home</Link>
  </main>;
}

createInertiaApp({
  resolve: name => ({ Home, About })[name],
  setup({ el, App, props }) {
    createRoot(el).render(<App {...props} />);
  }
});
