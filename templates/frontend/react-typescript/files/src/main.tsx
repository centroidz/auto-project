import { StrictMode, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

const tasks = ['Edit src/main.tsx', 'Run npm run build', 'Commit your first version'];

function App() {
  const [done, setDone] = useState<string[]>([]);
  function toggle(task: string) {
    setDone(items => items.includes(task) ? items.filter(t => t !== task) : [...items, task]);
  }
  return (
    <main className="min-h-screen bg-stone-100 px-6 py-20 text-stone-950">
      <section className="mx-auto max-w-xl">
        <div className="flex items-center gap-2 font-mono text-xs uppercase tracking-widest">
          <span className="size-3 rounded-full bg-emerald-600"/> React + Tailwind
        </div>
        <h1 className="mt-8 mb-12 text-5xl font-bold tracking-tight break-words">__APP_NAME__</h1>
        <div className="mb-4 flex justify-between text-sm font-medium">
          <h2>First steps</h2><span>{done.length} / {tasks.length}</span>
        </div>
        <div className="divide-y divide-stone-200 rounded-2xl border border-stone-200 bg-white shadow-sm">
          {tasks.map(task => (
            <label className="flex cursor-pointer items-center gap-4 p-5" key={task}>
              <input className="peer size-5 accent-emerald-700" type="checkbox"
                checked={done.includes(task)} onChange={() => toggle(task)} />
              <span className="peer-checked:text-stone-500 peer-checked:line-through">{task}</span>
            </label>
          ))}
        </div>
      </section>
    </main>
  );
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>);
