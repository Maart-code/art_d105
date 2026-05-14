from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem
from .forms import OrderItemForm

@login_required
def product_list(request):
    """បង្ហាញផលិតផល active ទាំងអស់ តម្រៀប A–Z"""
    products = Product.objects.filter(is_active=True)
    return render(request, 'sales/product_list.html', {'products': products})

@login_required
def product_detail(request, pk):
    """បង្ហាញព័ត៌មានលម្អិតសម្រាប់ផលិតផលតែមួយ"""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'sales/product_detail.html', {'product': product})

@login_required
def order_list(request):
    """បង្ហាញការបញ្ជាទិញទាំងអស់"""
    orders = Order.objects.all()
    return render(request, 'sales/order_list.html', {'orders': orders})

@login_required
def create_order(request):
    """បង្កើតការបញ្ជាទិញថ្មី"""
    order = Order.objects.create(
        cashier=request.user,
        status='open',
    )
    return redirect('add_item', pk=order.pk)

@login_required
def add_item(request, pk):
    """បន្ថែមទំនិញទៅក្នុង order ជាមួយការបញ្ចុះតម្លៃជា %"""
    order = get_object_or_404(Order, pk=pk)

    # If the order is already paid, don't allow adding more items; show receipt instead
    if order.status != 'open':
        return redirect('order_receipt', pk=order.pk)

    if request.method == 'POST':
        # Logic for 'Complete Checkout' button
        if 'mark_paid' in request.POST:
            order.status = 'paid'
            order.save()
            # Redirect directly to the professional receipt view
            return redirect('order_receipt', pk=order.pk)

        item_form = OrderItemForm(request.POST)
        if item_form.is_valid():
            item = item_form.save(commit=False)
            item.order = order
            item.unit_price = item.product.price 
            item.save()
            return redirect('add_item', pk=order.pk)
    else:
        item_form = OrderItemForm()

    return render(request, 'sales/add_item.html', {
        'order':     order,
        'item_form': item_form,
        'items':     order.items.select_related('product'),
    })

@login_required
def cancel_order(request, pk):
    """បោះបង់ការបញ្ជាទិញ"""
    order = get_object_or_404(Order, pk=pk)
    order.status = 'cancelled'
    order.save()
    return redirect('order_list')

@login_required
def order_receipt(request, pk):
    """បង្ហាញវិក្កយបត្រ (Receipt) សម្រាប់បោះពុម្ព"""
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'sales/order_receipt.html', {'order': order})