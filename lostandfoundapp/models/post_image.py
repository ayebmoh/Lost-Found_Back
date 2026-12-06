# lostandfoundapp/models/post_image.py
from django.db import models
from django.utils import timezone
from .post import Post

class PostImage(models.Model):
    id = models.BigAutoField(primary_key=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="post_images")
    url = models.URLField()              # secure URL from Cloudinary
    public_id = models.CharField(max_length=200, blank=True, default="")  # for deletion if needed
    position = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(fields=["post", "position"], name="uniq_post_image_position"),
        ]
