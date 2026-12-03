from rest_framework import serializers

from .models import Account


class PositiveIntegerPaiseField(serializers.Field):
    def to_internal_value(self, data):
        if type(data) is not int or data <= 0:
            raise serializers.ValidationError("Must be a positive integer.")
        return data

    def to_representation(self, value):
        return value


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ("id", "balance_paise")
        read_only_fields = ("id", "balance_paise")


class AmountSerializer(serializers.Serializer):
    amount_paise = PositiveIntegerPaiseField()


class TransferSerializer(serializers.Serializer):
    from_account = PositiveIntegerPaiseField()
    to_account = PositiveIntegerPaiseField()
    amount_paise = PositiveIntegerPaiseField()

    def validate(self, attrs):
        if attrs["from_account"] == attrs["to_account"]:
            raise serializers.ValidationError("Accounts must be different.")
        return attrs
