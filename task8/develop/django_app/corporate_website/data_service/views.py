from .models import Documents
from .serializers import DocumentSerializers
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView, Response, smart_str
from django.http import FileResponse

class GetDocuments(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Documents.objects.all()
    serializer_class = DocumentSerializers
    
    def get_queryset(self):
        queryset = super().get_queryset()
        print(self.request.user.is_admin)
        catagory = self.request.query_params.get('catagory')
        if catagory:
            queryset = queryset.filter(catagory=catagory)
        if not self.request.user.is_admin:
            queryset = queryset.filter(is_secret=False)
        return queryset
    

class DowloadDocument(APIView):
    permission_classes = [IsAuthenticated]
    methods = ['GET']

    def get(self, request, *args, **kwargs):
        document_id = kwargs.get('id')
        try:
            document = Documents.objects.get(id=document_id)
            if document.is_secret and not request.user.is_admin:
                return Response({'detail': 'У вас нет доступа к этому документу.'}, status=403)
            return FileResponse(document.file.open(), as_attachment=True, filename=smart_str(document.name))
        except Documents.DoesNotExist:
            return Response({'detail': 'Документ не найден.'}, status=404)
