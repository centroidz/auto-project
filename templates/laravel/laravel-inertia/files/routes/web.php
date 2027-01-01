<?php

use Illuminate\Support\Facades\Route;
use Inertia\Inertia;
use Inertia\Middleware;

Route::middleware(Middleware::class)->group(function () {
    Route::get('/', fn () => Inertia::render('Home', ['project' => '__APP_NAME__']));
    Route::get('/about', fn () => Inertia::render('About', ['version' => app()->version()]));
});
