from rest_framework import serializers
from .models import DatasetHistory


class DatasetHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DatasetHistory
        fields = '__all__'


class UploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files are allowed.")
        return value
