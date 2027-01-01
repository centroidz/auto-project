import Checklist from './checklist';

export default function Home() {
  return (
    <main>
      <small>NEXT.JS / APP ROUTER</small>
      <h1>__APP_NAME__</h1>
      <p>Start with the server page in <code>app/page.jsx</code>.</p>
      <Checklist tasks={['Customize this page', 'Add a route', 'Build for production']} />
      <a href="/health">Check service health →</a>
    </main>
  );
}
