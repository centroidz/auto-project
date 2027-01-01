import { mkdirSync, readdirSync, readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { pathToFileURL } from 'node:url';
import { config } from './config.mjs';

function migrate(db) {
  const dir = new URL('./migrations/', import.meta.url);
  db.exec('BEGIN IMMEDIATE');
  try {
    db.exec('CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY)');
    const applied = db.prepare('SELECT 1 FROM migrations WHERE name = ?');
    const record = db.prepare('INSERT INTO migrations (name) VALUES (?)');
    for (const file of readdirSync(dir).filter(f => f.endsWith('.sql')).sort()) {
      if (applied.get(file)) continue;
      db.exec(readFileSync(new URL(file, dir), 'utf8'));
      record.run(file);
    }
    db.exec('COMMIT');
  } catch (error) {
    db.exec('ROLLBACK');
    throw error;
  }
}

export function openDatabase(path) {
  mkdirSync(dirname(path), { recursive: true });
  const db = new DatabaseSync(path);
  try {
    db.exec('PRAGMA busy_timeout = 5000');
    migrate(db);
    return db;
  } catch (error) {
    db.close();
    throw error;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const db = openDatabase(config.database);
  try {
    if (process.argv[2] === 'seed') {
      db.prepare(`INSERT INTO products (name, description, price_cents, quantity)
                  VALUES (?, ?, ?, ?) ON CONFLICT(name) DO NOTHING`)
        .run('Sample Product', 'Seed example', 15000, 10);
    }
    console.log('Database ready:', config.database);
  } finally {
    db.close();
  }
}
