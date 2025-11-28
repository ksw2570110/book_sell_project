from django.contrib import admin
from .models import Category, Book, Order, OrderItem, CartItem

# --- Book Admin ---
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'category', 'price', 'stock_quantity')
    list_filter = ('category', 'author')
    search_fields = ('title', 'author', 'isbn')

# --- Order Admin ---
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('price',) 

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'order_date', 'total_amount', 'status')
    list_filter = ('status', 'order_date')
    search_fields = ('user__username', 'id')
    inlines = [OrderItemInline]

# --- Registering Models ---
admin.site.register(Category)
admin.site.register(Book, BookAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(CartItem)
