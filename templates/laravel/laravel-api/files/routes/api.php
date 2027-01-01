<?php

use App\Http\Controllers\ProductController;
use Illuminate\Support\Facades\Route;

Route::pattern('product', '[0-9]+');
Route::apiResource('v1/products', ProductController::class);
