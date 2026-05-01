from django.urls import path
from . import views

app_name = "payment"

urlpatterns = [
    path("buy/<int:pk>/", views.buy_item, name="buy_item"),
    path("success/<int:order_id>/", views.payment_success, name="payment_success"),
    path("webhook/", views.stripe_webhook, name="stripe_webhook"),
]
