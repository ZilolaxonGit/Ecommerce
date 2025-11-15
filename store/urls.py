from django.urls import path, include
from .views import *
from rest_framework.routers import SimpleRouter

# Product and Category User URLS
urlpatterns = [

    # Categories
    path('categories/', CategoryListAPIView.as_view(), name='category-list'),
    path('categories/<slug:slug>/', CategoryDetailAPIView.as_view(), name='category-detail'),

    # Product Details
    path('products/<slug:slug>/related/', ProductRelatedListAPIView.as_view(), name='product-related'),
    path('products/<slug:slug>/reviews/', ReviewListCreateAPIView.as_view(), name='products-review'),
    path('products/top/', TopProductsListAPIView.as_view(), name='products-top'),

    # Products
    path('products/', ProductListAPIView.as_view(), name='proudcts-list'),
    path('products/<slug:slug>/', ProductDetailAPIView.as_view(), name='proudcts-detail'),

    # Cart
    path('cart/', CartListAPIView.as_view(), name='cart-list'),
    path('cart/add/', CartCreateAPIView.as_view(), name='cart-add'),
    path('cart/update/', CartUpdateView.as_view(), name='cart-update'),
    path('cart/remove/<int:pk>/', CartDeleteView.as_view(), name='cart-remove'),
    path('cart/clear/', CartClearAPIView.as_view(), name='cart-clear'),

    # Wishlist
    path('wishlist/', WishlistListAPIView.as_view(), name='wishlist'),
    path('wishlist/add/<int:product_id>/', WishlistCreateAPIView.as_view(), name='wishlist-create'),
    path('wishlist/remove/<int:product_id>/', WishlistDeleteAPIView.as_view(), name='wishlist-delete'),

    # Order
    path('checkout/', CheckoutAPIView.as_view(), name='checkout'),
    path('orders/', OrderListDetailAPIView.as_view(), name='order-list'),
    path('orders/<int:pk>/', OrderListDetailAPIView.as_view(), name='order-detail'),
    path('orders/<int:pk>/cancel/', OrderCancelAPIView.as_view(), name='order-cancel'),

    # stats
    path('statistics/', AdminStatsAPIView.as_view(), name='admin-stats'),
    
]

# Admin URLS

router = SimpleRouter()

router.register('admin/products', AdminProductModelViewSet, basename='admin-products')
router.register('address', AddressViewSet, basename='addresses')

urlpatterns += [
    path('', include(router.urls)),
    path('admin/categories/', AdminCategoryCreateAPIView.as_view(), name='admin-categories'),
    path('admin/orders/', AdminOrderAPIView.as_view(), name='admin-order-list'),
    path('admin/orders/<int:pk>/', AdminOrderUpdateAPIView.as_view(), name='admin-update'),
]