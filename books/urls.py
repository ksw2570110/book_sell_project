from django.urls import path
from . import views

urlpatterns = [
    # Book Catalog & Management
    path('', views.book_list, name='book_list'), 
    path('<int:pk>/', views.book_detail, name='book_detail'), 
    path('add/', views.add_book, name='add_book'), 
    path('<int:pk>/edit/', views.edit_book, name='edit_book'),
    
    # E-commerce Logic
    path('cart/add/<int:book_id>/', views.add_to_cart, name='add_to_cart'), 
    path('cart/', views.view_cart, name='view_cart'), 
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'), 
    path('checkout/', views.checkout, name='checkout'), 
    path('orders/', views.order_history, name='order_history'), 
    path('contact/', views.contact_us, name='contact_us'),

    path('', views.home_page, name='home'), 
    path('catalog/', views.book_list, name='book_list'),

    
]