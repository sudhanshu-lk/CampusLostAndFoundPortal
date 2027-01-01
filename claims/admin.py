from django.contrib import admin
from .models import Claim,ClaimAnswer,VerificationQuestion
admin.site.register([Claim,ClaimAnswer,VerificationQuestion])
