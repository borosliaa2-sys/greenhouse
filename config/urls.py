from django.contrib import admin
from django.urls import path

from page import health, views

urlpatterns = [
    # سلامت (بدون مصرف دیتابیس) — برای UptimeRobot و Render
    path("healthz", health.healthz, name="healthz"),
    path("healthz/", health.healthz),
    path("readyz", health.readyz, name="readyz"),
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("article/<slug:slug>/", views.article_detail, name="article_detail"),
    path("cart/", views.cart_view, name="cart_view"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("cart/qty/<int:product_id>/", views.cart_set_qty, name="cart_set_qty"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/success/", views.order_success, name="order_success"),
]
