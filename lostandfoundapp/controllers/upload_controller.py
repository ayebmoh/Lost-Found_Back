# lostandfoundapp/controllers/upload_controller.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import  status
import cloudinary.uploader as cu
class ImageUploadView(APIView):
    """
    Multipart upload from mobile:
      - key: file
    Returns:
      { "url": "<secure_url>", "public_id": "<public_id>" }
    """

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get("file")
        if not file_obj:
            return Response({"detail": "file is required"}, status=400)
        try:
            res = cu.upload(file_obj, folder="lostandfound/posts")  # optional folder
            return Response({
                "url": res.get("secure_url"),
                "public_id": res.get("public_id")
            }, status=201)
        except Exception as e:
            return Response({"detail": str(e)}, status=500)
