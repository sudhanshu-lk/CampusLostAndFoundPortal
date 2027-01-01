
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .models import LostItem, FoundItem, Notification
from .forms import LostItemForm, FoundItemForm
from claims.models import VerificationQuestion


def admin_only(user):
    return user.is_authenticated and user.role == "admin"


def student_only(user):
    return user.is_authenticated and user.role == "student"


@login_required
def report_lost(request):
    if not student_only(request.user):
        return redirect("admin_dashboard")

    if request.method == "POST":
        form = LostItemForm(request.POST)

        if form.is_valid():
            item = form.save(commit=False)
            item.reported_by = request.user
            item.save()

            messages.success(request, "Lost item report submitted.")
            return redirect("student_dashboard")

    else:
        form = LostItemForm()

    return render(request, "items/report_lost.html", {"form": form})


@login_required
def register_found(request):
    if not admin_only(request.user):
        return redirect("student_dashboard")

    if request.method == "POST":
        form = FoundItemForm(request.POST, request.FILES)

        questions = request.POST.getlist("question[]")
        answers = request.POST.getlist("answer[]")

        if form.is_valid():
            item = form.save(commit=False)
            item.registered_by = request.user
            item.save()

            for question, answer in zip(questions, answers):
                if question.strip() and answer.strip():
                    VerificationQuestion.objects.create(
                        found_item=item,
                        question=question.strip(),
                        correct_answer=answer.strip()
                    )

            # Notify students with matching lost reports
            for lost in LostItem.objects.filter(
                status="reported"
            ).select_related("reported_by"):

                if (
                    lost.category.lower() == item.category.lower()
                    or lost.item_name.lower() in item.item_name.lower()
                    or item.item_name.lower() in lost.item_name.lower()
                ):
                    Notification.objects.create(
                        user=lost.reported_by,
                        message=f"Possible match found for your report: {item.item_name}",
                        url=reverse("found_detail", args=[item.pk])
                    )

            messages.success(
                request,
                "Found item registered and QR generated."
            )

            return redirect("admin_dashboard")

    else:
        form = FoundItemForm()

    return render(
        request,
        "items/register_found.html",
        {"form": form}
    )


@login_required
def edit_found_item(request, item_id):
    if not admin_only(request.user):
        messages.error(request, "Admin access required.")
        return redirect("student_dashboard")

    item = get_object_or_404(FoundItem, pk=item_id)

    if request.method == "POST":
        form = FoundItemForm(
            request.POST,
            request.FILES,
            instance=item
        )

        question_ids = request.POST.getlist("question_id[]")
        questions = request.POST.getlist("question[]")
        answers = request.POST.getlist("answer[]")

        if form.is_valid():

            valid_questions = []

            for qid, question, answer in zip(
                question_ids,
                questions,
                answers
            ):
                question = question.strip()
                answer = answer.strip()

                if question and answer:
                    valid_questions.append(
                        (qid, question, answer)
                    )

            if not valid_questions:
                messages.error(
                    request,
                    "At least one verification question is required."
                )

            else:
                form.save()

                saved_ids = []

                for qid, question, answer in valid_questions:

                    obj = None

                    if qid:
                        obj = VerificationQuestion.objects.filter(
                            pk=qid,
                            found_item=item
                        ).first()

                    if obj:
                        obj.question = question
                        obj.correct_answer = answer
                        obj.save()

                    else:
                        obj = VerificationQuestion.objects.create(
                            found_item=item,
                            question=question,
                            correct_answer=answer
                        )

                    saved_ids.append(obj.pk)

                # Delete questions removed by Admin
                item.verification_questions.exclude(
                    pk__in=saved_ids
                ).delete()

                messages.success(
                    request,
                    "Found item and verification questions updated successfully."
                )

                return redirect("admin_dashboard")

    else:
        form = FoundItemForm(instance=item)

    questions = item.verification_questions.all()

    return render(
        request,
        "items/edit_found_item.html",
        {
            "form": form,
            "item": item,
            "questions": questions
        }
    )


@login_required
def found_detail(request, pk):
    item = get_object_or_404(FoundItem, pk=pk)

    return render(
        request,
        "items/found_detail.html",
        {"item": item}
    )


@login_required
def qr_item_detail(request, token):
    if not admin_only(request.user):
        return redirect("student_dashboard")

    item = get_object_or_404(
        FoundItem,
        qr_token=token
    )

    return render(
        request,
        "items/found_detail.html",
        {"item": item}
    )


@login_required
def print_qr(request, pk):
    if not admin_only(request.user):
        return redirect("student_dashboard")

    item = get_object_or_404(FoundItem, pk=pk)

    return render(
        request,
        "items/print_qr.html",
        {"item": item}
    )
