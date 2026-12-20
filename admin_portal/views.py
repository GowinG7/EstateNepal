from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from apps.accounts.forms import LoginForm, UserProfileForm
from apps.accounts.models import User


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_administrator:
            return redirect('dashboards:admin')
        logout(request)

    form = LoginForm(request, data=request.POST or None)
    for field in form.fields.values():
        field.widget.attrs['class'] = 'form-control'

    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if not user.is_administrator:
            form.add_error(None, 'This account does not have administrator access.')
        else:
            login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboards:admin')

    return render(request, 'admin/login.html', {'form': form})


@login_required
def profile(request):
    if not request.user.is_administrator:
        messages.error(request, 'Administrator access is required.')
        return redirect('accounts:login')

    form = UserProfileForm(request.POST or None, request.FILES or None, instance=request.user.profile)
    for field in form.fields.values():
        field.widget.attrs.setdefault('class', 'form-control')

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')

    return render(request, 'admin/profile.html', {'form': form})
