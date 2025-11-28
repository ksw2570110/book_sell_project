from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model() 

# --- Category Model ---
class Category(models.Model):
    """Book categories (e.g., Fiction, Science, History)"""
    name = models.CharField(max_length=100, unique=True, verbose_name="Category Name")

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
    def __str__(self):
        return self.name

# --- Book Model ---
class Book(models.Model):
    """Book details for inventory and sale"""
    title = models.CharField(max_length=200, verbose_name="Title")
    author = models.CharField(max_length=100, verbose_name="Author")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN")
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        verbose_name="Category"
    )
    price = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Price")
    stock_quantity = models.IntegerField(default=1, verbose_name="Stock Quantity")
    cover_image = models.ImageField(upload_to='book_covers', blank=True, null=True, verbose_name="Cover Image")
    
    class Meta:
        verbose_name = "Book"
        verbose_name_plural = "Books"
    def __str__(self):
        return f"{self.title} by {self.author} (￥{self.price})"

# --- E-commerce Models ---

class Order(models.Model):
    """Record of a user's purchase"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Buyer")
    order_date = models.DateTimeField(auto_now_add=True, verbose_name="Order Date")
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00, verbose_name="Total Amount")
    
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending', verbose_name="Status")
    
    class Meta:
        ordering = ['-order_date']
        verbose_name = "Order"
        verbose_name_plural = "Orders"

class OrderItem(models.Model):
    """Items within a specific order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    # Price at the time of purchase
    price = models.DecimalField(max_digits=6, decimal_places=2) 
    
    def get_total_price(self):
        return self.price * self.quantity

    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"
        
class CartItem(models.Model):
    """Items currently in a logged-in user's shopping cart"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    
    def get_total_price(self):
        return self.book.price * self.quantity

    class Meta:
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"