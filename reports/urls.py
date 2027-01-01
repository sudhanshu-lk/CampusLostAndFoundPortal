from django.urls import path
from . import views
urlpatterns=[path("monthly/",views.monthly_report,name="monthly_report"),path("excel/",views.export_excel,name="export_excel")]
