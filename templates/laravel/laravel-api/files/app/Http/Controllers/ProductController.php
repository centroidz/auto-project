<?php

namespace App\Http\Controllers;

use App\Models\Product;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;

class ProductController
{
    public function index(Request $request)
    {
        $query = $request->validate([
            'search' => 'sometimes|string|max:120',
            'page' => 'sometimes|integer|min:1',
            'limit' => 'sometimes|integer|between:1,100',
        ]);
        $products = Product::query()
            ->when(isset($query['search']), fn ($q) => $q->where('name', 'like', '%'.$query['search'].'%'))
            ->orderBy('id')->paginate($query['limit'] ?? 20);

        return ['success' => true, 'data' => $products->items(), 'pagination' => [
            'page' => $products->currentPage(), 'limit' => $products->perPage(),
            'total' => $products->total(), 'pages' => $products->lastPage(),
        ]];
    }

    public function show(Product $product)
    {
        return ['success' => true, 'data' => $product];
    }

    public function store(Request $request)
    {
        $product = Product::create($this->fields($request));
        return response()->json($this->show($product->refresh()), 201)
            ->header('Location', '/api/v1/products/'.$product->id);
    }

    public function update(Request $request, Product $product)
    {
        $product->update($this->fields($request, $product));
        return $this->show($product->refresh());
    }

    public function destroy(Product $product)
    {
        $product->delete();
        return response()->noContent();
    }

    private function fields(Request $request, ?Product $product = null): array
    {
        $presence = $request->isMethod('patch') ? 'sometimes' : 'required';
        $unique = Rule::unique('products', 'name');
        if ($product) {
            $unique->ignore($product);
        }
        $fields = $request->validate([
            'name' => [$presence, 'required', 'string', 'max:120', $unique],
            'description' => [$request->isMethod('put') ? 'present' : 'sometimes', 'nullable', 'string', 'max:2000'],
            'price' => [$presence, 'required', 'numeric', 'decimal:0,2', 'between:0,999999999.99'],
            'quantity' => [$presence, 'required', 'integer', 'between:0,2147483647'],
        ]);
        abort_if(!$fields, 422, 'Supply at least one field.');
        if (array_key_exists('description', $fields)) {
            $fields['description'] ??= '';
        }
        return $fields;
    }
}
