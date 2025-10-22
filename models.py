from django.db import models
from django.contrib.auth.models import User
import os
from django.utils import timezone

# Define the upload path function FIRST
def meter_reading_upload_path(instance, filename):
    """
    File will be uploaded to:
    MEDIA_ROOT/meter_readings/user_<id>/<timestamp>_<filename>
    """
    # Get file extension
    ext = filename.split('.')[-1]
    # Create unique filename with timestamp
    new_filename = f"{timezone.now().strftime('%Y%m%d_%H%M%S')}_{instance.user.username}.{ext}"
    return f'meter_readings/user_{instance.user.id}/{new_filename}'

class MeterReading(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    meter_reader = models.ForeignKey(User, on_delete=models.CASCADE, 
                                   related_name='meter_readings', null=True, blank=True)
    reading_value = models.DecimalField(max_digits=10, decimal_places=2)
    reading_date = models.DateField()
    reading_type = models.CharField(max_length=20, choices=[('current', 'Current'), ('previous', 'Previous')])
    submitted_at = models.DateTimeField(auto_now_add=True)
    image_proof = models.ImageField(upload_to=meter_reading_upload_path, null=True, blank=True)
    
    def __str__(self):
        return f"Meter Reading - {self.user.username} - {self.reading_date}"
    
    def delete(self, *args, **kwargs):
        # Delete associated image file when record is deleted
        if self.image_proof:
            if os.path.isfile(self.image_proof.path):
                os.remove(self.image_proof.path)
        super().delete(*args, **kwargs)

class Bill(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    meter_reading = models.ForeignKey(MeterReading, on_delete=models.CASCADE)
    bill_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    due_date = models.DateField()
    generated_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue')
    ], default='pending')
    consumption_units = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    def calculate_bill(self):
        # KSEB tariff calculation (simplified)
        base_charge = 50  # Fixed charge
        unit_rate = 5.0   # Rate per unit
        
        self.consumption_units = self.meter_reading.reading_value
        self.bill_amount = base_charge + (self.consumption_units * unit_rate)
        self.save()
    
    def __str__(self):
        return f"Bill #{self.id} - {self.user.username} - ₹{self.bill_amount}"

class Payment(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE)
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=20, choices=[
        ('online', 'Online'),
        ('cash', 'Cash'),
        ('card', 'Card')
    ])
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    
    def __str__(self):
        return f"Payment for Bill #{self.bill.id}"