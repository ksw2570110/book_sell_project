from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q 
from django.db import transaction
from .models import Book, Category, CartItem, Order, OrderItem
from .forms import BookForm, ContactForm
from django.core.mail import send_mail
from django.conf import settings  


# --- Helper function for Cart Item Count ---
def get_cart_item_count(user):
    if user.is_authenticated:
        return CartItem.objects.filter(user=user).count()
    return 0

# --- Book Catalog & Management ---
def book_list(request):
    search_query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    
    books = Book.objects.all()
    
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) | 
            Q(author__icontains=search_query) |
            Q(isbn__icontains=search_query)
        )
        messages.info(request, f"Showing results for '{search_query}'.")
        
    if category_id:
        books = books.filter(category__id=category_id)
        
    context = {
        'books': books.order_by('title'),
        'search_query': search_query,
        'categories': Category.objects.all(),
        'selected_category': category_id,
        'cart_item_count': get_cart_item_count(request.user),
    }
    # Rendering to 'category.html' as requested previously for book listing
    return render(request, 'books/category.html', context)

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    context = {
        'book': book,
        'cart_item_count': get_cart_item_count(request.user),
    }
    return render(request, 'books/book_detail.html', context)

@login_required
def add_book(request):
    if not request.user.is_superuser:
        messages.error(request, "Permission denied.")
        return redirect('book_list')

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES) 
        if form.is_valid():
            form.save() 
            messages.success(request, f"'{form.cleaned_data['title']}' added successfully.")
            return redirect('book_list')
    else:
        form = BookForm()
        
    context = {'form': form, 'title': 'Add New Book', 'cart_item_count': get_cart_item_count(request.user)}
    return render(request, 'books/add_edit_book.html', context)

@login_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if not request.user.is_superuser:
        messages.error(request, "Permission denied.")
        return redirect('book_list')

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f"'{book.title}' updated successfully.")
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
        
    context = {'form': form, 'title': 'Edit Book', 'cart_item_count': get_cart_item_count(request.user)}
    return render(request, 'books/add_edit_book.html', context)

# --- E-commerce Logic ---
@login_required
def add_to_cart(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    quantity = int(request.POST.get('quantity', 1)) 
    
    if quantity <= 0:
        messages.error(request, "Quantity must be at least 1.")
        return redirect('book_detail', pk=book_id)

    if quantity > book.stock_quantity:
        messages.error(request, f"'{book.title}' is out of stock. Only {book.stock_quantity} available.")
        return redirect('book_detail', pk=book_id)

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user, 
        book=book,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    messages.success(request, f"'{book.title}' added to cart.")
    return redirect('book_detail', pk=book_id) 

@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('book')
    subtotal = sum(item.get_total_price() for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'cart_item_count': get_cart_item_count(request.user),
    }
    return render(request, 'books/view_cart.html', context)

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    
    if request.method == 'POST':
        item_name = cart_item.book.title
        cart_item.delete()
        messages.info(request, f"'{item_name}' removed from cart.")
    
    return redirect('view_cart')

@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('book_list')

    subtotal = sum(item.get_total_price() for item in cart_items)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    total_amount=subtotal,
                    status='Pending'
                )
                
                for item in cart_items:
                    if item.quantity > item.book.stock_quantity:
                        raise Exception(f"Stock not available for '{item.book.title}'.") 
                    
                    OrderItem.objects.create(
                        order=order,
                        book=item.book,
                        quantity=item.quantity,
                        price=item.book.price 
                    )
                    
                    item.book.stock_quantity -= item.quantity
                    item.book.save()
                
                cart_items.delete()
                
                messages.success(request, f"Order #{order.id} placed successfully.")
                return redirect('order_history')
        except Exception as e:
            messages.error(request, f"Checkout error: {e}")
            return redirect('view_cart')
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'cart_item_count': get_cart_item_count(request.user),
    }
    return render(request, 'books/checkout.html', context)

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    
    context = {
        'orders': orders,
        'cart_item_count': get_cart_item_count(request.user),
    }
    return render(request, 'books/order_history.html', context)




# ... (Include the get_cart_item_count helper function here) ...

def contact_us(request):
    """Handles the contact form submission and sends an email."""
    form = ContactForm()
    
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            
            name = form.cleaned_data['name']
            from_email = form.cleaned_data['email']
            message = form.cleaned_data['message']
            
            subject = f"New Contact Message from {name}"
            full_message = f"From: {name} ({from_email})\n\nMessage:\n{message}"
            
            try:
                # Sends the email using your settings.py configuration
                send_mail(
                    subject,
                    full_message,
                    settings.EMAIL_HOST_USER, 
                    [settings.DEFAULT_FROM_EMAIL], # Admin email address to receive the message
                    fail_silently=False,
                )
                messages.success(request, "Your message has been sent successfully!")
                return redirect('book_list')
                
            except Exception as e:
                messages.error(request, f"There was an error sending your message. Check your EMAIL_HOST_PASSWORD. Error: {e}")
                
    context = {
        'form': form,
        'cart_item_count': get_cart_item_count(request.user),
    }
    return render(request, 'books/contact.html', context)


def home_page(request):
    
    context = {
        'cart_item_count': 0,
    }
    
    return render(request, 'books/book_list.html', context) 