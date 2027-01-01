from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.db.models import Count
from openpyxl import Workbook
from items.models import LostItem, FoundItem
from claims.models import Claim

@login_required
def monthly_report(request):
    if request.user.role!="admin": return redirect("student_dashboard")
    now=timezone.localtime()
    lost=LostItem.objects.filter(created_at__year=now.year,created_at__month=now.month).count()
    found=FoundItem.objects.filter(created_at__year=now.year,created_at__month=now.month).count()
    returned=FoundItem.objects.filter(status="claimed",created_at__year=now.year,created_at__month=now.month).count()
    return render(request,"reports/monthly.html",{"lost":lost,"found":found,"returned":returned,"month":now.strftime("%B %Y")})

@login_required
def export_excel(request):
    if request.user.role!="admin": return redirect("student_dashboard")
    wb=Workbook(); ws=wb.active; ws.title="Monthly Report"
    ws.append(["Type","Item","Category","Date","Status","Reported by / Registered by"])
    for x in LostItem.objects.select_related("reported_by"):
        ws.append(["Lost",x.item_name,x.category,str(x.lost_date),x.status,x.reported_by.username])
    for x in FoundItem.objects.select_related("registered_by"):
        ws.append(["Found",x.item_name,x.category,str(x.found_date),x.status,x.registered_by.username if x.registered_by else ""])
    response=HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"]='attachment; filename="campus_lost_found_report.xlsx"'
    wb.save(response); return response
