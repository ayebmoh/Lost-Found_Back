from rest_framework import serializers
from lostandfoundapp.models import User

class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["device_id", "device_brand", "full_name"]

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id","composite_key","api_key","device_id","device_brand","full_name","created_at","updated_at"]
        read_only_fields = ["id","composite_key", "api_key","device_id","device_brand","created_at","updated_at"]

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["full_name"]
