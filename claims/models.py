from django.conf import settings
from django.db import models
from items.models import FoundItem

class VerificationQuestion(models.Model):
    found_item=models.ForeignKey(FoundItem,on_delete=models.CASCADE,related_name="verification_questions")
    question=models.CharField(max_length=255)
    correct_answer=models.CharField(max_length=255)
    def __str__(self): return self.question

class Claim(models.Model):
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="claims")
    found_item=models.ForeignKey(FoundItem,on_delete=models.CASCADE,related_name="claims")
    score=models.PositiveIntegerField(default=0)
    status=models.CharField(max_length=20,choices=[("pending","Pending"),("approved","Approved"),("rejected","Rejected")],default="pending")
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: unique_together=("student","found_item")
    
class ClaimAnswer(models.Model):
    claim=models.ForeignKey(Claim,on_delete=models.CASCADE,related_name="answers")
    question=models.ForeignKey(VerificationQuestion,on_delete=models.CASCADE)
    answer=models.TextField()
    is_correct=models.BooleanField(default=False)
