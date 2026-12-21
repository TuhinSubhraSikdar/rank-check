from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ProfileForm
from .models import Profile


@login_required
def settings_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your settings have been saved.")
        return redirect("settings")
    return render(request, "accounts/settings.html", {"form": form, "title": "Account settings"})


@login_required
@require_POST
def set_theme(request):
    theme = request.POST.get("theme")
    if theme not in Profile.Theme.values:
        return HttpResponseBadRequest("Invalid theme.")

    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.theme != theme:
        profile.theme = theme
        profile.save(update_fields=["theme"])

    next_path = request.POST.get("next", "")
    if not next_path.startswith("/") or not url_has_allowed_host_and_scheme(
        next_path, allowed_hosts={request.get_host()}
    ):
        next_path = "/"
    return redirect(next_path)
