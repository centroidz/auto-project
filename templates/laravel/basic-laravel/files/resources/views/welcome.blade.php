<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ config('app.name') }}</title>
    <style>
        body { max-width: 40rem; padding: 2rem; margin: 10vh auto; font: 1.1rem/1.6 system-ui; color: #392521; }
        h1 { overflow-wrap: anywhere; } a { color: #b93619; }
    </style>
</head>
<body>
    <main>
        <small>LARAVEL / BLADE</small>
        <h1>{{ config('app.name') }}</h1>
        <p>Edit <code>resources/views/welcome.blade.php</code> to start building.</p>
        <a href="/up">Check service health →</a>
    </main>
</body>
</html>
