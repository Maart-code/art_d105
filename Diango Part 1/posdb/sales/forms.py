from django import forms
from .models import OrderItem

class OrderItemForm(forms.ModelForm):
    """One line item to add to an order with Percentage Discount support."""
    
    class Meta:
        model = OrderItem
        # Updated field name to match the model
        fields = ['product', 'quantity', 'discount_percent']
        
        labels = {
            'product': 'ជ្រើសរើសផលិតផល',
            'quantity': 'ចំនួន',
            'discount_percent': 'បញ្ចុះតម្លៃ (%)',
        }

    def clean_quantity(self):
        """Validation: quantity must be at least 1."""
        qty = self.cleaned_data.get('quantity')
        if qty is not None and qty < 1:
            raise forms.ValidationError("Quantity must be at least 1.")
        return qty

    def clean_product(self):
        """Validation: product must be in stock."""
        product = self.cleaned_data.get('product')
        if product and product.stock <= 0:
            raise forms.ValidationError("This product is out of stock.")
        return product

    def clean_discount_percent(self):
        """Validation: percentage must be between 0 and 100."""
        discount = self.cleaned_data.get('discount_percent')
        if discount is not None:
            if discount < 0:
                raise forms.ValidationError("ការបញ្ចុះតម្លៃមិនអាចតូចជាង ០ បានទេ")
            if discount > 100:
                raise forms.ValidationError("ការបញ្ចុះតម្លៃមិនអាចលើសពី ១០០ ភាគរយបានទេ")
        return discount

    def clean(self):
        """
        General cleaning: Since we are using percentages (0-100), 
        we no longer need to check if the dollar amount exceeds the price 
        here, as clean_discount_percent handles the limit.
        """
        cleaned_data = super().clean()
        return cleaned_data