
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction

from items.models import FoundItem
from .models import Claim, ClaimAnswer


@login_required
def submit_claim(request, pk):

    if request.user.role != "student":
        return redirect("admin_dashboard")

    item = get_object_or_404(
        FoundItem,
        pk=pk,
        status="available"
    )

    questions = item.verification_questions.all()

    if not questions.exists():
        messages.error(
            request,
            "Admin has not added verification questions for this item."
        )
        return redirect("found_detail", pk=pk)

    if request.method == "POST":

        claim, created = Claim.objects.get_or_create(
            student=request.user,
            found_item=item
        )

        if not created and claim.status != "pending":
            messages.error(
                request,
                "Your claim has already been processed."
            )
            return redirect("student_dashboard")

        claim.answers.all().delete()

        score = 0

        for question in questions:

            answer = request.POST.get(
                f"q_{question.pk}", ""
            ).strip()

            correct = (
                answer.casefold()
                == question.correct_answer.strip().casefold()
            )

            ClaimAnswer.objects.create(
                claim=claim,
                question=question,
                answer=answer,
                is_correct=correct
            )

            score += int(correct)

        claim.score = score
        claim.status = "pending"
        claim.save()

        messages.success(
            request,
            f"Claim submitted. Your score: {score}/{questions.count()}"
        )

        return redirect("student_dashboard")

    return render(
        request,
        "claims/submit_claim.html",
        {
            "item": item,
            "questions": questions
        }
    )


@login_required
def claim_list(request):

    if request.user.role != "admin":
        return redirect("student_dashboard")

    claims = Claim.objects.select_related(
        "student",
        "found_item"
    ).prefetch_related(
        "answers__question"
    ).order_by("-score", "created_at")

    return render(
        request,
        "claims/claim_list.html",
        {"claims": claims}
    )


@login_required
def item_claims(request, token):

    if request.user.role != "admin":
        return redirect("student_dashboard")

    item = get_object_or_404(
        FoundItem,
        qr_token=token
    )

    claims = Claim.objects.filter(
        found_item=item
    ).select_related(
        "student",
        "found_item"
    ).prefetch_related(
        "answers__question"
    ).order_by("-score", "created_at")

    return render(
        request,
        "claims/claim_list.html",
        {
            "item": item,
            "claims": claims
        }
    )


@login_required
def claim_decision(request, pk, decision):

    if request.user.role != "admin":
        return redirect("student_dashboard")

    claim = get_object_or_404(
        Claim.objects.select_related("found_item"),
        pk=pk
    )

    if request.method != "POST":
        return redirect(
            "item_claims",
            token=claim.found_item.qr_token
        )

    if decision not in ["approve", "reject"]:
        return redirect("claim_list")

    with transaction.atomic():

        claim = Claim.objects.select_for_update().get(pk=pk)

        if claim.status != "pending":
            messages.warning(
                request,
                "This claim has already been processed."
            )

        elif decision == "approve":

            claim.status = "approved"
            claim.save()

            claim.found_item.status = "claimed"
            claim.found_item.save()

            Claim.objects.filter(
                found_item=claim.found_item,
                status="pending"
            ).exclude(
                pk=claim.pk
            ).update(status="rejected")

            messages.success(
                request,
                "Claim approved successfully."
            )

        else:

            claim.status = "rejected"
            claim.save()

            messages.success(
                request,
                "Claim rejected successfully."
            )

    return redirect(
        "item_claims",
        token=claim.found_item.qr_token
    )
