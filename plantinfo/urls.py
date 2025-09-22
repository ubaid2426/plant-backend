from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, FavoriteViewSet, OrderViewSet, NotificationViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
# we'll add favorites, orders, notifications as custom route sets
# register dummy viewsets to use DRF router (or map manually)
# For simplicity, use manual urls for custom ViewSets:

favorites_list = FavoriteViewSet.as_view({
    'get': 'list',
    'post': 'create',
})

favorites_toggle = FavoriteViewSet.as_view({
    'post': 'toggle',
})

orders_list = OrderViewSet.as_view({
    'get': 'list',
})

orders_purchase = OrderViewSet.as_view({
    'post': 'purchase',
})

notifications_list = NotificationViewSet.as_view({
    'get': 'list'
})

notifications_mark_read = NotificationViewSet.as_view({
    'post': 'mark_read'
})

urlpatterns = [
    path('plantinfo/', include(router.urls)),
    path('plantinfo/favorites/', favorites_list, name='favorites-list'),
    path('plantinfo/favorites/toggle/', favorites_toggle, name='favorites-toggle'),
    path('plantinfo/orders/', orders_list, name='orders-list'),
    path('plantinfo/orders/purchase/', orders_purchase, name='orders-purchase'),
    path('plantinfo/notifications/', notifications_list, name='notifications-list'),
    path('plantinfo/notifications/<int:pk>/mark-read/', notifications_mark_read, name='notifications-mark-read'),
]
