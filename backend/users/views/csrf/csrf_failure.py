"""
A refused form (CSRF check) usually means the page was open too long: the session ended, or the
user logged in or out in another tab, so the page's token is old. Instead of Django's 403 page:
  logout or login          -> the login page, with a note
  any other form           -> back to the same page, with a note to try again
Nothing is saved either way.
"""
from django.contrib import messages
from django.contrib.auth import logout
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme


def csrf_failure(request, reason=""):
    # Page scripts (exports, the regimen table...) get a plain refusal they can show
    if (request.headers.get("x-requested-with") == "XMLHttpRequest" or "json" in request.content_type
            or "json" in request.headers.get("accept", "")):
        return JsonResponse({"success": False, "error": "This page was open too long. Reload it and try again."}, status=403)
    login, logout_url = reverse("users:login"), reverse("users:logout")
    if request.path in (login, logout_url) or not request.user.is_authenticated:
        if request.path == logout_url:
            logout(request)
        messages.info(request, "Your session had ended or changed in another tab. Please log in again.")
        return redirect("users:login")
    messages.warning(request, "This page was open too long, so it wasn't saved. Please check it and try again.")
    back = request.META.get("HTTP_REFERER", "")
    if back and url_has_allowed_host_and_scheme(back, {request.get_host()}, request.is_secure()):
        return redirect(back)
    return redirect(request.get_full_path())
