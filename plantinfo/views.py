from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from decimal import Decimal
import json
from .models import Product, ProductImage, Favorite, Order, BuyerHistory, Notification
from .serializers import (
    ProductSerializer, ProductCreateSerializer, FavoriteSerializer,
    OrderSerializer, CreateOrderSerializer, NotificationSerializer
)

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProductCreateSerializer
        return ProductSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def add_image(self, request, pk=None):
        product = self.get_object()
        file = request.FILES.get('image')
        if not file:
            return Response({'detail': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)
        img = ProductImage.objects.create(product=product, image=file, alt_text=request.data.get('alt_text', ''))
        return Response({'id': img.id}, status=status.HTTP_201_CREATED)

class FavoriteViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        favs = Favorite.objects.filter(user=request.user).select_related('product')
        serializer = FavoriteSerializer(favs, many=True)
        return Response(serializer.data)

    def create(self, request):
        product_id = request.data.get('product')
        if not product_id:
            return Response({'detail': 'product id required'}, status=status.HTTP_400_BAD_REQUEST)
        product = get_object_or_404(Product, pk=product_id)
        fav, created = Favorite.objects.get_or_create(user=request.user, product=product)
        serializer = FavoriteSerializer(fav)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def toggle(self, request):
        """
        Toggle favorite: if exists delete, otherwise create
        """
        product_id = request.data.get('product')
        if not product_id:
            return Response({'detail': 'product id required'}, status=status.HTTP_400_BAD_REQUEST)
        product = get_object_or_404(Product, pk=product_id)
        fav_qs = Favorite.objects.filter(user=request.user, product=product)
        if fav_qs.exists():
            fav_qs.delete()
            return Response({'detail': 'removed from favorites'}, status=status.HTTP_200_OK)
        else:
            fav = Favorite.objects.create(user=request.user, product=product)
            serializer = FavoriteSerializer(fav)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

class OrderViewSet(viewsets.GenericViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    def list(self, request):
        qs = Order.objects.filter(buyer=request.user).order_by('-created_at')
        serializer = OrderSerializer(qs, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        order = get_object_or_404(Order, pk=pk, buyer=request.user)
        serializer = OrderSerializer(order)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def purchase(self, request, *args, **kwargs):
        try:
            order_data = json.loads(request.data.get('order_data', '{}'))
        except json.JSONDecodeError:
            return Response({"detail": "Invalid JSON"}, status=status.HTTP_400_BAD_REQUEST)
    
        products = order_data.get('products', [])
        payment_status = order_data.get('payment_status', 'pending')
    
        if not products:
            return Response({"detail": "No products provided"}, status=status.HTTP_400_BAD_REQUEST)
    
        created_orders = []
        for item in products:
            product = get_object_or_404(Product, pk=item.get('id'))
            quantity = int(item.get('quantity', 1))
    
            order = Order.objects.create(
                buyer=request.user,
                product=product,
                quantity=quantity,
                unit_price=product.price,
                payment_status=payment_status
            )
            created_orders.append(order)
    
        return Response(OrderSerializer(created_orders, many=True).data, status=status.HTTP_201_CREATED)






class NotificationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        qs = Notification.objects.filter(user=request.user).order_by('-created_at')
        serializer = NotificationSerializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = get_object_or_404(Notification, pk=pk, user=request.user)
        notif.read = True
        notif.save()
        return Response({'detail': 'marked read'})

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, read=False).update(read=True)
        return Response({'detail': 'all marked read'})
