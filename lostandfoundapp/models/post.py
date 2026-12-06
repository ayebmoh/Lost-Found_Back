# lostandfoundapp/models/post.py
from django.db import models
from django.utils import timezone
from lostandfoundapp.models import User

class Post(models.Model):
    LOST, FOUND = "Lost", "Found"
    TYPE_CHOICES = [(LOST, "Lost"), (FOUND, "Found")]

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    owner = models.CharField(max_length=120, blank=True,null="True", default="")  
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    type = models.CharField(max_length=5, choices=TYPE_CHOICES)
    category = models.CharField(max_length=80, blank=True, default="")        
    city = models.CharField(max_length=80, blank=True, default="")
    location = models.CharField(max_length=255, blank=True, default="")         
    date = models.DateTimeField(null=True, blank=True)                        
    contact_phone = models.CharField(max_length=50, blank=True, default="")    
    contact_facebook = models.CharField(max_length=255, blank=True, default="")  
    contact_instagram = models.CharField(max_length=64, blank=True, default="") 
    reward_offered = models.BooleanField(default=False)                         
    status = models.CharField(max_length=10, choices=[("open","open"),("closed","closed")], default="open")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["type", "created_at"]),
            models.Index(fields=["city"]),
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["category"]),
            models.Index(fields=["status"]),
        ]
