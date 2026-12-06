# lostandfoundapp/controllers/user_controller.py
from rest_framework import status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from lostandfoundapp.serializers.user import UserCreateSerializer, UserSerializer, UserUpdateSerializer
from lostandfoundapp.models import User

class UserViewSet(mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin,
                  mixins.ListModelMixin,
                  viewsets.GenericViewSet):
    queryset = User.objects.all().order_by("-created_at")
    lookup_field = "id"

    def get_serializer_class(self):
        if self.action == "register":
            return UserCreateSerializer
        if self.action in ("update", "partial_update"):
            return UserUpdateSerializer
        return UserSerializer

    @action(methods=["post"], detail=False, url_path="register")
    def register(self, request):
        ser = UserCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        # lookup by composite (brand:id). If found, reuse; else create.
        composite = f"{data['device_brand']}:{data['device_id']}".strip()
        user = User.objects.filter(composite_key=composite).first()
        created = False
        if not user:
            user = User.objects.create(
                device_id=data["device_id"],
                device_brand=data["device_brand"],
                full_name=data.get("full_name", "")
            )
            created = True
        return Response({"created": created, "user": UserSerializer(user).data},
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(methods=["get"], detail=False, url_path="lookup")
    def lookup(self, request):
        """
        GET /api/users/lookup/?device_id=...&device_brand=...
        Returns 200 with {"found": true/false, "user": {...}?}
        """
        device_id = request.query_params.get("device_id")
        device_brand = request.query_params.get("device_brand")
        if not device_id or not device_brand:
            return Response({"detail": "device_id and device_brand are required."}, status=400)

        composite = f"{device_brand}:{device_id}".strip()
        user = User.objects.filter(composite_key=composite).first()
        if not user:
            return Response({"found": False}, status=200)
        return Response({"found": True, "user": UserSerializer(user).data}, status=200)
