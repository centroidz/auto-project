'use client';

import { useState } from 'react';

export default function Checklist({ tasks }) {
  const [done, setDone] = useState([]);
  return (
    <section>
      <h2>First steps · {done.length}/{tasks.length}</h2>
      {tasks.map(task => (
        <label key={task}>
          <input type="checkbox" checked={done.includes(task)}
            onChange={() => setDone(current => current.includes(task)
              ? current.filter(t => t !== task) : [...current, task])} />
          <span>{task}</span>
        </label>
      ))}
    </section>
  );
}
