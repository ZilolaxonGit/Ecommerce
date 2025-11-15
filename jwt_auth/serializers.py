from rest_framework.serializers import ModelSerializer, CharField
from django.contrib.auth.models import User


class RegisterSerializer(ModelSerializer):
    password = CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ("username", "first_name", "password")

    def create(self, validated_data):
        user = User(username=validated_data["username"],
                    first_name=validated_data["first_name"]
                    )
        user.set_password(validated_data["password"])
        user.save()
        return user
    
class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'date_joined')