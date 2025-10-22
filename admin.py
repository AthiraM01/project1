from django.contrib import admin
from .models import MeterReading, Bill, Payment

@admin.register(MeterReading)
class MeterReadingAdmin(admin.ModelAdmin):
    list_display = ['user', 'reading_value', 'reading_date', 'meter_reader', 'reading_type']
    list_filter = ['reading_date', 'reading_type']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'bill_amount', 'status', 'due_date', 'generated_date']
    list_filter = ['status', 'generated_date']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    readonly_fields = ['generated_date']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['bill', 'payment_amount', 'payment_method', 'payment_date']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['bill__user__username', 'transaction_id']
    readonly_fields = ['payment_date']