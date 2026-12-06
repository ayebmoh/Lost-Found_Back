# lostandfoundapp/controllers/post_controller.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db import transaction
from django.db.models import Q
from django.conf import settings
import cloudinary.uploader as cu
import os

from lostandfoundapp.models import Post, PostImage, User
from lostandfoundapp.serializers.post import PostSerializer, PostImageSerializer, MAX_IMAGES

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    # ---------- LIST/FILTER ----------
    def get_queryset(self):
        qs = super().get_queryset()
        user_id = self.request.query_params.get("user")
        if user_id:
            qs = qs.filter(user_id=user_id)  # filter by string user id
        p = self.request.query_params
        if t := p.get("type"):
            qs = qs.filter(type=t)
        if c := p.get("city"):
            qs = qs.filter(city__iexact=c)
        if s := p.get("status"):
            qs = qs.filter(status=s)
        if q := p.get("q"):
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return qs

    # ---------- CREATE ----------

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        print("Creating post with data:", request.data)
        data = request.data.dict()   # converts non-file fields to a plain dict

        user_id = data.get("user")
        if not user_id:
            return Response({"detail": "User ID is required."}, status=400)

        # Fetch user object by ID
        try:
            user_obj = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "Invalid user id."}, status=400)

        # Upload images to Cloudinary
        files = request.FILES.getlist("images")
        uploaded = []
        for i, f in enumerate(files[:MAX_IMAGES]):
            up = cu.upload(f, folder="lostandfound/posts")
            uploaded.append({
                "url": up.get("secure_url"),
                "position": i,
                "public_id": up.get("public_id")
            })

        # Prepare payload for serializer
        payload = {
            "user": user_obj.id,
            "owner": user_obj.full_name,   # 👈 inject username into post
            "type": data.get("type"),
            "category": data.get("category", ""),
            "city": data.get("city", ""),
            "location": data.get("location", ""),
            "date": data.get("date"),
            "title": data.get("title"),
            "description": data.get("description", ""),
            "reward_offered": data.get("rewardOffered", False),
            "status": data.get("status", "open"),   # 👈 changed from "active" → "open" to match model choices
            "contact_phone": data.get("contact_phone", ""),
            "contact_facebook": data.get("contact_facebook", ""),
            "contact_instagram": data.get("contact_instagram", ""),
            "images": uploaded,
        }
        print("Payload for serializer:", payload)
        serializer = self.get_serializer(data=payload)
        serializer.is_valid(raise_exception=True)
        post = serializer.save()
        return Response(self.get_serializer(post).data, status=status.HTTP_201_CREATED)

        data = request.data.copy()

        # Determine user
        user_obj = None
        if request.user and not request.user.is_anonymous:
            user_obj = request.user
            print(f"Authenticated user ID: {user_obj.id}")
        else:
            # If using device key, verify against backend env
            device_key = request.headers.get("X-Device-Key") or request.META.get("HTTP_X_DEVICE_KEY")
            expected_key = settings.CLOUDINARY_API_KEY  # Assuming device key is same as API key for simplicity
            if not device_key or device_key != expected_key:
                return Response({"detail": "Invalid device key."}, status=403)
            print(f"Device key verified. No numeric user assigned.")

            # Optionally, get user from user_id if provided
            user_id = data.get("user")
            if user_id:
                try:
                    user_obj = User.objects.get(id=user_id)
                except User.DoesNotExist:
                    return Response({"detail": "Invalid user id."}, status=400)

        # Upload images to Cloudinary
        files = request.FILES.getlist("images")
        uploaded = []
        for i, f in enumerate(files[:MAX_IMAGES]):
            up = cu.upload(f, folder="lostandfound/posts")
            uploaded.append({
                "url": up.get("secure_url"),
                "position": i,
                "public_id": up.get("public_id")
            })

        # Prepare payload for serializer
        payload = {
            "user": user_obj.id if user_obj else None,
            "type": data.get("type"),
            "owner": user_obj.full_name if user_obj else "annonymous",   
            "category": data.get("category", ""),
            "city": data.get("city", ""),
            "location": data.get("location", ""),
            "date": data.get("date"),
            "title": data.get("title"),
            "description": data.get("description", ""),
            "reward_offered": data.get("rewardOffered", False),
            "status": data.get("status", "active"),
            "contact_phone": data.get("contact_phone", ""),
            "contact_facebook": data.get("contact_facebook", ""),
            "contact_instagram": data.get("contact_instagram", ""),
            "images": uploaded,
        }

        serializer = self.get_serializer(data=payload)
        serializer.is_valid(raise_exception=True)
        post = serializer.save()
        return Response(self.get_serializer(post).data, status=status.HTTP_201_CREATED)
    # ---------- HELPERS ----------
    def _upload_file_list(self, files, start_pos=0):
        out = []
        for i, f in enumerate(files[:MAX_IMAGES - start_pos]):
            up = cu.upload(f, folder="lostandfound/posts")
            out.append({
                "url": up.get("secure_url"),
                "position": start_pos + i,
                "public_id": up.get("public_id")
            })
        return out

    def _replace_images_with(self, post, items):
        PostImage.objects.filter(post=post).delete()
        bulk = []
        for idx, data in enumerate(items[:MAX_IMAGES]):
            ser = PostImageSerializer(data=data)
            ser.is_valid(raise_exception=True)
            bulk.append(PostImage(
                post=post,
                url=ser.validated_data["url"],
                position=data.get("position", idx),
                public_id=data.get("public_id", ""),
            ))
        PostImage.objects.bulk_create(bulk)

   