
from rest_framework import serializers

class TaskInputSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    title = serializers.CharField()
    due_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    importance = serializers.IntegerField(required=False, default=5)
    estimated_hours = serializers.FloatField(required=False, default=1.0)
    dependencies = serializers.ListField(child=serializers.IntegerField(), required=False, default=list)
