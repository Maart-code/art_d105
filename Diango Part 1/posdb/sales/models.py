from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('food',        'អាហារ និងភេសជ្ជៈ'),
        ('electronics', 'អេឡិចត្រូនិក'),
        ('clothing',    'សម្លៀកបំពាក់'),
        ('household',   'គ្រឿងសង្ហារឹម'),
        ('other',       'ផ្សេងៗ'),
    ]

    name       = models.CharField(max_length=200)
    category   = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price      = models.DecimalField(max_digits=8, decimal_places=2)
    stock      = models.PositiveIntegerField(default=0)
    barcode    = models.CharField(max_length=50, unique=True, blank=True)
    is_active  = models.BooleanField(default=True)
    image      = models.ImageField(upload_to='products/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} — ${self.price} (ស្តុក: {self.stock})"

    class Meta:
        ordering = ['name']


class Order(models.Model):
    STATUS_CHOICES = [
        ('open',       'បានបើក'),
        ('paid',       'បានបង់'),
        ('refunded',   'បានសង'),
        ('cancelled',  'បានលុបចោល'),
    ]

    cashier    = models.ForeignKey(
                    User,
                    on_delete=models.SET_NULL,
                    null=True,
                    related_name='orders',
                 )
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    notes      = models.TextField(blank=True)

    @property
    def total_discount(self):
        """Calculate total dollar amount discounted from all items"""
    # Change item.discount to the percentage calculation logic
        return sum((item.unit_price * item.quantity) * (item.discount_percent / 100) for item in self.items.all())

    @property
    def total(self):
        """Final total price after all percentage discounts are applied"""
    # Simply sum the subtotals of all items
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f"ការបញ្ជាទិញ #{self.pk} [{self.status.upper()}] — ${self.total:.2f}"

    class Meta:
        ordering = ['-created_at']


class OrderItem(models.Model):
    order      = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product    = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity   = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    
    # --- ផ្នែកបន្ថែមថ្មី៖ ការបញ្ចុះតម្លៃ ---
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    @property
    def discount_amount(self):
        """Calculates the actual dollar amount saved"""
        return (self.unit_price * self.quantity) * (self.discount_percent / 100)

    @property
    def subtotal(self):
        """(Price * Qty) minus the percentage discount"""
        total_before = self.unit_price * self.quantity
        return total_before - self.discount_amount

    def __str__(self):
        return f"{self.product.name} ({self.discount_percent}%)"