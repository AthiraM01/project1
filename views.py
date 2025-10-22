from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import MeterReading, Bill, Payment
from .forms import MeterReadingForm, PaymentForm  # Fixed import

@login_required
def submit_meter_reading(request):
    profile = request.user.userprofile
    
    if profile.role != 'meter_reader':
        messages.error(request, 'Access denied. Meter Reader role required.')
        return redirect('home')
    
    if request.method == 'POST':
        form = MeterReadingForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                meter_reading = form.save(commit=False)
                meter_reading.meter_reader = request.user
                meter_reading.save()
                
                # Automatically generate bill
                generate_bill(meter_reading)
                
                messages.success(request, 'Meter reading submitted successfully! Bill generated.')
                return redirect('meter_reader_dashboard')
            except Exception as e:
                messages.error(request, f'Error submitting reading: {str(e)}')
    else:
        form = MeterReadingForm()
    
    return render(request, 'billing/meter_reading.html', {'form': form})

@login_required
def meter_reader_dashboard(request):
    """Meter Reader Dashboard"""
    profile = request.user.userprofile
    
    if profile.role != 'meter_reader':
        messages.error(request, 'Access denied. Meter Reader role required.')
        return redirect('home')
    
    # Get meter reading statistics
    total_readings = MeterReading.objects.filter(meter_reader=request.user).count()
    
    # Today's readings count
    from django.utils import timezone
    from datetime import datetime
    today_readings = MeterReading.objects.filter(
        meter_reader=request.user,
        submitted_at__date=timezone.now().date()
    ).count()
    
    return render(request, 'billing/meter_reader_dashboard.html', {
        'total_readings': total_readings,
        'today_readings': today_readings,
    })

@login_required
def view_bills(request):
    bills = Bill.objects.filter(user=request.user).order_by('-generated_date')
    
    # Calculate statistics
    total_bills = bills.count()
    paid_bills = bills.filter(status='paid').count()
    pending_bills = bills.filter(status='pending').count()
    overdue_bills = bills.filter(status='overdue').count()
    
    return render(request, 'billing/bill_list.html', {
        'bills': bills,
        'total_bills': total_bills,
        'paid_bills': paid_bills,
        'pending_bills': pending_bills,
        'overdue_bills': overdue_bills,
    })

@login_required
def bill_details(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id, user=request.user)
    return render(request, 'billing/bill_details.html', {'bill': bill})

@login_required
def make_payment(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id, user=request.user)
    
    if bill.status == 'paid':
        messages.warning(request, 'This bill has already been paid.')
        return redirect('bill_details', bill_id=bill.id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            try:
                payment = form.save(commit=False)
                payment.bill = bill
                payment.payment_amount = bill.bill_amount
                payment.save()
                
                # Update bill status
                bill.status = 'paid'
                bill.save()
                
                messages.success(request, 'Payment completed successfully!')
                return redirect('bill_details', bill_id=bill.id)
            except Exception as e:
                messages.error(request, f'Error processing payment: {str(e)}')
    else:
        form = PaymentForm()
    
    return render(request, 'billing/make_payment.html', {
        'form': form,
        'bill': bill
    })

def generate_bill(meter_reading):
    # Get previous reading for the same user
    previous_reading = MeterReading.objects.filter(
        user=meter_reading.user,
        reading_type='previous'
    ).order_by('-reading_date').first()
    
    # Calculate consumption
    if previous_reading and meter_reading.reading_type == 'current':
        consumption = meter_reading.reading_value - previous_reading.reading_value
    else:
        consumption = meter_reading.reading_value
    
    # Create bill with due date 30 days from generation
    due_date = timezone.now().date() + timedelta(days=30)
    
    bill = Bill.objects.create(
        user=meter_reading.user,
        meter_reading=meter_reading,
        consumption_units=consumption,
        due_date=due_date
    )
    bill.calculate_bill()
    
    return bill