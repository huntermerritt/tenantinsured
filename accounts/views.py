from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.core.cache import cache
from django.http import HttpResponseForbidden
from .forms import SignUpForm


class CustomLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def dispatch(self, request, *args, **kwargs):
        # Rate limiting for login attempts
        ip = self.get_client_ip(request)
        cache_key = f"login_attempts_{ip}"
        attempts = cache.get(cache_key, 0)

        if attempts >= 5:  # Block after 5 failed attempts
            messages.error(request, "Too many login attempts. Please try again later.")
            return HttpResponseForbidden(
                "Too many login attempts. Please try again later."
            )

        return super().dispatch(request, *args, **kwargs)

    def form_invalid(self, form):
        # Increment failed login attempts
        ip = self.get_client_ip(self.request)
        cache_key = f"login_attempts_{ip}"
        attempts = cache.get(cache_key, 0) + 1
        cache.set(cache_key, attempts, 300)  # 5 minutes timeout

        return super().form_invalid(form)

    def form_valid(self, form):
        # Reset failed login attempts on success
        ip = self.get_client_ip(self.request)
        cache_key = f"login_attempts_{ip}"
        cache.delete(cache_key)

        return super().form_valid(form)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip


def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect("dashboard")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})
