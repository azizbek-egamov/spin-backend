from rest_framework.serializers import ModelSerializer
from api.models import Gift, SovgaOlganlar

class GiftsSerializer(ModelSerializer):
    class Meta:
        model = Gift
        fields = "__all__"

class SovgaOlganSer(ModelSerializer):
    class Meta:
        model = SovgaOlganlar
        fields = "__all__"

class SovgaOlganlarSerializer(ModelSerializer):
    class Meta:
        model = SovgaOlganlar
        fields = ['user', 'gift']