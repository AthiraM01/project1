from django import forms
from .models import MeterReading, Payment

class MeterReadingForm(forms.ModelForm):
    class Meta:
        model = MeterReading
        fields = ['user', 'reading_value', 'reading_date', 'reading_type', 'image_proof']
        widgets = {
            'reading_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'reading_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'user': forms.Select(attrs={'class': 'form-control'}),
            'reading_type': forms.Select(attrs={'class': 'form-control'}),
            'image_proof': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'})
        }
    
    def clean_image_proof(self):
        image = self.cleaned_data.get('image_proof')
        if image:
            # Validate file size (5MB limit)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file too large ( > 5MB )")
            # Validate file type
            if not image.content_type.startswith('image/'):
                raise forms.ValidationError("File type is not supported. Please upload an image.")
        return image

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['payment_method', 'transaction_id']
        widgets = {
            'payment_method': forms.Select(attrs={'class': 'form-control'}),
            'transaction_id': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Enter transaction ID (optional)'
            })
        }
    
    def clean_transaction_id(self):
        transaction_id = self.cleaned_data.get('transaction_id')
        # If transaction ID is provided, ensure it's unique
        if transaction_id and Payment.objects.filter(transaction_id=transaction_id).exists():
            raise forms.ValidationError("This transaction ID already exists.")
        return transaction_id