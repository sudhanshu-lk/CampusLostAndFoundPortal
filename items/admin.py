from django.contrib import admin
from .models import LostItem,FoundItem,Notification
admin.site.register([LostItem,FoundItem,Notification])
