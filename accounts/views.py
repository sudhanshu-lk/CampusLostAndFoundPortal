import os
import tempfile

from django.core.management import call_command
from django.db import transaction

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect

from .forms import RegisterForm, LoginForm
from items.models import LostItem, FoundItem
from claims.models import Claim


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.role = "student"
            user.save()

            messages.success(
                request,
                "Registration successful. Please login."
            )
            return redirect("login")

    else:
        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        role = request.POST.get("role")

        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"]
            )

            if user and user.role == role:
                login(request, user)

                if user.role == "admin":
                    return redirect("admin_dashboard")

                return redirect("student_dashboard")

            messages.error(
                request,
                "Invalid login details or selected role."
            )

    else:
        form = LoginForm()

    return render(
        request,
        "accounts/login.html",
        {"form": form}
    )


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def student_dashboard(request):

    if request.user.role != "student":
        return redirect("admin_dashboard")

    lost = LostItem.objects.filter(
        reported_by=request.user
    ).order_by("-created_at")

    found = FoundItem.objects.filter(
        status="available"
    ).order_by("-created_at")

    claims = Claim.objects.filter(
        student=request.user
    ).select_related("found_item")

    notices = request.user.notifications.order_by(
        "-created_at"
    )[:10]

    return render(
        request,
        "accounts/student_dashboard.html",
        {
            "lost_items": lost,
            "found_items": found,
            "claims": claims,
            "notices": notices
        }
    )


@login_required
def admin_dashboard(request):

    if request.user.role != "admin":
        return redirect("student_dashboard")

    lost_items = LostItem.objects.select_related(
        "reported_by"
    ).order_by("-created_at")

    found_items = FoundItem.objects.order_by(
        "-created_at"
    )

    pending_claims = Claim.objects.filter(
        status="pending"
    ).count()

    return render(
        request,
        "accounts/admin_dashboard.html",
        {
            "lost_items": lost_items,
            "found_count": found_items.count(),
            "pending_claims": pending_claims,
            "recent_found": found_items
        }
    )

@user_passes_test(lambda user: user.is_authenticated and user.is_superuser)
def restore_database(request):

    if request.method == "POST":
        backup_file = request.FILES.get("backup_file")

        if not backup_file:
            messages.error(request, "Please select backup file.")
            return redirect("restore_database")

        if not backup_file.name.endswith(".json"):
            messages.error(request, "Only JSON backup files are allowed.")
            return redirect("restore_database")

        if backup_file.size > 5 * 1024 * 1024:
            messages.error(request, "File size must be below 5 MB.")
            return redirect("restore_database")

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".json", delete=False
            ) as temp_file:

                temp_path = temp_file.name

                for chunk in backup_file.chunks():
                    temp_file.write(chunk)

            with transaction.atomic():

                # Clear existing PostgreSQL data
                call_command(
                    "flush",
                    interactive=False,
                    verbosity=0
                )

                # Restore old database
                call_command(
                    "loaddata",
                    temp_path,
                    verbosity=0
                )

                # Configure Render admin again
                call_command("create_render_admin")

            messages.success(
                request,
                "Database restored successfully!"
            )

            return redirect("login")

        except Exception as e:
            messages.error(
                request,
                f"Restore failed: {str(e)}"
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

    return render(
        request,
        "restore/restore_database.html"
    )