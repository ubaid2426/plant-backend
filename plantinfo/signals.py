from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from django.conf import settings

from .models import Favorite, Notification, Order, BuyerHistory

User = settings.AUTH_USER_MODEL

@receiver(post_save, sender=Favorite)
def favorite_created_notification(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        product = instance.product
        title = f"Added to favorites: {product.name}"
        message = f"You added '{product.name}' to your favorites."
        Notification.objects.create(
            user=user,
            title=title,
            message=message,
            related_product=product,
            created_at=timezone.now()
        )

@receiver(post_save, sender=Order)
def order_created_notification_and_history(sender, instance, created, **kwargs):
    if created:
        order = instance
        buyer = order.buyer
        title = f"Order placed: {order.product.name if order.product else 'Product'}"
        message = f"Your order #{order.pk} for '{order.product.name if order.product else ''}' has been placed. Amount: {order.total_price}."
        Notification.objects.create(
            user=buyer,
            title=title,
            message=message,
            related_order=order,
            related_product=order.product,
            created_at=timezone.now()
        )

        # create BuyerHistory
        BuyerHistory.objects.create(
            order=order,
            buyer_name=getattr(buyer, 'get_full_name', lambda: '')() or getattr(buyer, 'username', str(buyer)),
            product_name=order.product.name if order.product else '',
            amount=order.total_price,
            quantity=order.quantity,
            heading_category=order.product.heading_category if order.product else '',
            select_category=order.product.category if order.product else '',
            date=order.created_at,
            email=getattr(buyer, 'email', ''),
            buyer_id=getattr(buyer, 'id', None),
            payment_status=order.payment_status
        )
