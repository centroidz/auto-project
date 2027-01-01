<?php

use Illuminate\Support\Facades\Route;

Route::get('/', fn () => ['service' => '__APP_NAME__', 'products' => '/api/v1/products']);
