from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import stripe
from item.models import Item
from .models import Order, Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def buy_item(request, pk):
    try:
        item = get_object_or_404(Item, pk=pk)
    except:
        messages.error(request, "Item not found.")
        return redirect("item:items")

    if item.is_sold:
        messages.error(request, "This item has already been sold.")
        return redirect("item:detail", pk=pk)

    if request.method == "POST":
        # Create order
        order = Order.objects.create(item=item, buyer=request.user)

        try:
            # Create Stripe checkout session
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[
                    {
                        "price_data": {
                            "currency": "usd",
                            "product_data": {
                                "name": item.name,
                                "description": item.description or "",
                            },
                            "unit_amount": int(
                                item.price * 100
                            ),  # Stripe expects cents
                        },
                        "quantity": 1,
                    }
                ],
                mode="payment",
                success_url=request.build_absolute_uri(f"/payment/success/{order.id}/"),
                cancel_url=request.build_absolute_uri(f"/item/{item.id}/"),
                metadata={"order_id": order.id},
            )

            return JsonResponse({"checkout_url": checkout_session.url})
        except stripe.error.StripeError as e:
            order.delete()  # Clean up the order if Stripe fails
            return JsonResponse(
                {"error": "Payment processing failed. Please try again."}, status=400
            )
        except Exception as e:
            order.delete()  # Clean up the order if something else fails
            return JsonResponse(
                {"error": "An unexpected error occurred. Please try again."}, status=500
            )

    return render(request, "payment/buy.html", {"item": item})


@login_required
def payment_success(request, order_id):
    try:
        order = get_object_or_404(Order, id=order_id, buyer=request.user)
        return render(request, "payment/success.html", {"order": order})
    except:
        messages.error(request, "Order not found or access denied.")
        return redirect("item:items")


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

    if not sig_header:
        return JsonResponse({"error": "Missing signature header"}, status=400)

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return JsonResponse({"error": "Invalid payload"}, status=400)
    except stripe.error.SignatureVerificationError:
        return JsonResponse({"error": "Invalid signature"}, status=400)
    except Exception as e:
        return JsonResponse({"error": "Webhook processing error"}, status=400)

    try:
        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            order_id = session["metadata"].get("order_id")

            if not order_id:
                return JsonResponse({"error": "Missing order ID"}, status=400)

            order = Order.objects.get(id=order_id)

            # Mark item as sold
            order.item.is_sold = True
            order.item.save()

            # Mark order as completed
            order.is_completed = True
            order.save()

            # Create payment record
            Payment.objects.create(
                order=order,
                stripe_charge_id=session.get("payment_intent", ""),
                amount=order.item.price,
            )
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": "Database error"}, status=500)

    return JsonResponse({"status": "success"})
