from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.shortcuts import render, redirect
from item.models import Category, Item

# Create your views here. 9:10 django finds it in templates/core

from .forms import SignupForm


class CustomLoginView(auth_views.LoginView):
    def form_invalid(self, form):
        messages.error(
            self.request, "Login failed. Please check your username and password."
        )
        return super().form_invalid(form)


class CustomLogoutView(auth_views.LogoutView):
    http_method_names = ["get", "post", "options"]
    next_page = "core:index"


def index(request):
    items = Item.objects.filter(is_sold=False)[0:6]
    categories = Category.objects.all()

    return render(
        request,
        "core/index.html",
        {
            "categories": categories,
            "items": items,
        },
    )


def contact(request):
    return render(request, "core/contact.html")


def signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect("/login/")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SignupForm()

    return render(request, "core/signup.html", {"form": form})


def custom_404(request, exception):
    return render(request, "core/404.html", status=404)


def custom_500(request):
    return render(request, "core/500.html", status=500)
