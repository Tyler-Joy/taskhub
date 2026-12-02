from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, TaskForm
from .models import Task


def can_view_task(user, task):
    return task.owner_id == user.pk or user.has_perm("tasks.view_all_tasks")


def can_edit_task(user, task):
    return task.owner_id == user.pk or user.has_perm("tasks.change_any_task")


def can_delete_task(user, task):
    return task.owner_id == user.pk or user.has_perm("tasks.delete_any_task")


class CustomLoginView(LoginView):
    template_name = "tasks/login.html"
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegistrationForm()

    return render(request, "tasks/register.html", {"form": form})


@login_required
def dashboard(request):
    is_moderator = request.user.has_perm("tasks.view_all_tasks")
    if is_moderator:
        task_list = Task.objects.select_related("owner").all()
    else:
        task_list = Task.objects.filter(owner=request.user)

    return render(
        request,
        "tasks/dashboard.html",
        {"tasks": task_list, "is_moderator": is_moderator},
    )


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task.objects.select_related("owner"), pk=pk)
    if not can_view_task(request.user, task):
        raise PermissionDenied

    return render(
        request,
        "tasks/task_detail.html",
        {
            "task": task,
            "can_edit": can_edit_task(request.user, task),
            "can_delete": can_delete_task(request.user, task),
        },
    )


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            return redirect("task_detail", pk=task.pk)
    else:
        form = TaskForm()

    return render(request, "tasks/task_form.html", {"form": form, "page_title": "Create a task"})


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not can_edit_task(request.user, task):
        raise PermissionDenied

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect("task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task)

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "page_title": "Edit task", "task": task},
    )


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not can_delete_task(request.user, task):
        raise PermissionDenied

    if request.method == "POST":
        task.delete()
        return redirect("dashboard")

    return render(request, "tasks/task_confirm_delete.html", {"task": task})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return render(request, "tasks/logout.html")
