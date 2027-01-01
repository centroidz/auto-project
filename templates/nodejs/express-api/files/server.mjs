import { makeServer } from './app.mjs';
import { config } from './config.mjs';

const server = makeServer();
server.listen(config.port, config.host, () => console.log('Listening on port', config.port));
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => {
    server.close();
    setTimeout(() => server.closeAllConnections(), 10000).unref();
  });
}
