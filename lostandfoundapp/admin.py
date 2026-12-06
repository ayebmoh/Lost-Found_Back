from django.contrib import admin
from lostandfoundapp.models import User , Post , PostImage

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "device_brand", "device_id", "created_at")
    search_fields = ("full_name", "device_id", "device_brand", "id")
    list_filter = ("device_brand", "created_at")

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id","type","title","city","status","user","created_at")
    list_filter = ("type","status","city","created_at")
    search_fields = ("title","description","city","user__id")

@admin.register(PostImage)
class PostImageAdmin(admin.ModelAdmin):
    list_display = ("id","post","position","url","created_at")
    list_filter = ("position","created_at")
    search_fields = ("post__id","url")