### Build the React client

Use Node.js 22.12+ and npm 10+ for the frontend. Follow the API runtime requirements above too. The CLI runs this build during **--install**.

~~~sh
npm --prefix client install
npm --prefix client run build
~~~

After starting the server, open [the inventory manager](__URL__/app/). The root URL shows API information. In client/src, edit main.jsx for the UI or api.js for the JSON client. Rebuild after edits. The generated public/app directory is disposable. Keep source files in client/ and restart the API after the first build.

Optional hot reload runs in a second terminal with **npm --prefix client run dev**. Open the Vite address ending in /app/. The development proxy reads the API address from client/backend.js. Update that address if you change the API port. Production requests use the same origin.
