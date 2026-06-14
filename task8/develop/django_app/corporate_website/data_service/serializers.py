from rest_framework import serializers
from .models import Documents


class DocumentSerializers(serializers.ModelSerializer):

    class Meta:
        model = Documents
        fields = ['id', 'name', 'type', 'size', 'uploadedBy', 'uploadedAt', 'category']
