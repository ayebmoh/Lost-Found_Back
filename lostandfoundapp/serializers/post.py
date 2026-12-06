# lostandfoundapp/serializers/post.py
from rest_framework import serializers
from lostandfoundapp.models import Post, PostImage

MAX_IMAGES = 6

class PostImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostImage
        fields = ["id", "url", "position", "public_id"]
        read_only_fields = ["id", "public_id"]

class PostSerializer(serializers.ModelSerializer):
    images = PostImageSerializer(many=True, write_only=True, required=False)
    image_urls = serializers.SerializerMethodField(read_only=True)
    rewardOffered = serializers.BooleanField(source="reward_offered", required=False)
    createdAt = serializers.DateTimeField(source="created_at", read_only=True)
    updatedAt = serializers.DateTimeField(source="updated_at", read_only=True)
    ownerId = serializers.CharField(source="user_id", read_only=True)  

    class Meta:
        model = Post
        fields = [
            "id", "type", "category", "city", "location", "date",
            "title", "description","owner",
            "image_urls", "images",
            "contact_phone", "contact_facebook", "contact_instagram",
            "rewardOffered", "status",
            "createdAt", "updatedAt", "ownerId",
        ]
        read_only_fields = ["id", "image_urls", "createdAt", "updatedAt", "ownerId"]

    def get_image_urls(self, obj):
        return [pi.url for pi in obj.post_images.all()]

    def _save_images(self, post, images):
        if not images:
            return
        normalized = []
        for idx, img in enumerate(images[:MAX_IMAGES]):
            normalized.append(PostImage(
                post=post,
                url=img.get("url"),
                position=img.get("position", idx),
            ))
        PostImage.objects.filter(post=post).delete()
        PostImage.objects.bulk_create(normalized)

    def create(self, validated_data):
        images = validated_data.pop("images", None)

        # user_id from request context
        request = self.context.get("request")
        if request:
            user_id = request.data.get("user")
        else:
            user_id = None
        if not user_id:
            raise serializers.ValidationError({"user": "This field is required."})
        validated_data["user_id"] = str(user_id)

        post = Post.objects.create(**validated_data)
        self._save_images(post, images)
        return post

    def update(self, instance, validated_data):
        images = validated_data.pop("images", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if images is not None:
            self._save_images(instance, images)
        return instance
