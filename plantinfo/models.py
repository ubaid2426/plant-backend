from decimal import Decimal
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator

User = settings.AUTH_USER_MODEL  # or get_user_model()

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('indoor', 'Indoor'),
        ('outdoor', 'Outdoor'),
        ('garden', 'Garden'),
        ('office', 'Office'),
        ('other', 'Other'),
    ]

    SIZE_CHOICES = [
        ('S', 'Small'),
        ('M', 'Medium'),
        ('L', 'Large'),
        ('XL', 'Extra Large'),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='other')
    heading_category = models.CharField(max_length=255, blank=True, null=True)  # e.g., country
    popular = models.BooleanField(default=False)
    recommended = models.BooleanField(default=False)
    heart = models.BooleanField(default=False)  # generic flag
    height = models.FloatField(blank=True, null=True)
    width = models.FloatField(blank=True, null=True)
    size = models.CharField(max_length=2, choices=SIZE_CHOICES, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Image for {self.product.name}"

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user} -> {self.product}"

class Order(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name='orders')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    # total_price = models.DecimalField(max_digits=14, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.unit_price:
            # fallback to product price
            self.unit_price = (self.product.price if self.product else Decimal('0.00'))
        self.total_price = Decimal(self.unit_price) * Decimal(self.quantity)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.pk} by {self.buyer}"

class BuyerHistory(models.Model):
    # modeled similarly to your DonationHistory example but for purchases
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='history')
    buyer_name = models.CharField(max_length=255, null=True, blank=True)
    product_name = models.CharField(max_length=255, null=True, blank=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    quantity = models.IntegerField(null=True, blank=True)
    heading_category = models.CharField(max_length=255, null=True, blank=True)
    select_category = models.CharField(max_length=255, null=True, blank=True)
    date = models.DateTimeField(default=timezone.now)
    email = models.EmailField(max_length=255, null=True, blank=True)
    buyer_id = models.IntegerField(null=True, blank=True)
    payment_image = models.ImageField(upload_to='payment_images/', null=True, blank=True)
    product_image = models.ImageField(upload_to='category_images/', null=True, blank=True)
    payment_status = models.CharField(max_length=20, default='Pending')

    def __str__(self):
        return f"BuyerHistory for Order #{self.order_id}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    read = models.BooleanField(default=False)
    related_order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    related_product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Notif to {self.user}: {self.title}"
