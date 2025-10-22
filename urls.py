from django.urls import path
from . import views

urlpatterns = [
    path('meter-reader/dashboard/', views.meter_reader_dashboard, name='meter_reader_dashboard'),
    path('submit-reading/', views.submit_meter_reading, name='submit_meter_reading'),
    path('bills/', views.view_bills, name='view_bills'),
    path('bill/<int:bill_id>/', views.bill_details, name='bill_details'),
    path('payment/<int:bill_id>/', views.make_payment, name='make_payment'),
]