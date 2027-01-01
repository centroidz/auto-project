from django.http import JsonResponse
from django.urls import include, path
from rest_framework.routers import SimpleRouter
from products.views import ProductViewSet

router = SimpleRouter(trailing_slash=False)
router.register("products", ProductViewSet)


def index(request):
    return JsonResponse({"service": "__APP_NAME__", "products": "/api/v1/products"})


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [path("", index), path("health", health), path("api/v1/", include(router.urls))]
