from django import forms
from .models import Book, Category
# books/forms.py (Add this new class)
from django import forms
# Keep existing imports: from .models import Book, Category

class BookForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        empty_label="Select Category",
        label="Category"
    )
    
    class Meta:
        model = Book
        fields = ['title', 'author', 'isbn', 'category', 'price', 'stock_quantity', 'cover_image'] 
        
        labels = {
            'title': 'Book Title',
            'author': 'Author Name',
            'isbn': 'ISBN Number',
            'price': 'Price',
            'stock_quantity': 'Stock Quantity',
            'cover_image': 'Cover Image',
        }
        
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
        }



class ContactForm(forms.Form):
    """Form for users to send messages to the site admin."""
    name = forms.CharField(
        max_length=100, 
        label="Your Name",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your name'})
    )
    email = forms.EmailField(
        label="Your Email",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@domain.com'})
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Your message here...'}),
        label="Message"
    )