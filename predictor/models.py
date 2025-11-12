from django.db import models

# Create your models here.
from django.contrib.auth.models import User

class RegistrationInfo(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    username = models.CharField(max_length=15)
    email = models.EmailField(max_length=254)

    def __str__(self):
        return self.user.username
    
class BreakdownData(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    income = models.FloatField()
    goal_duration = models.IntegerField(max_length=4)
    goal_amount = models.FloatField()

    def __str__(self):
        return f"{self.user.username} - {self.goal_amount}"