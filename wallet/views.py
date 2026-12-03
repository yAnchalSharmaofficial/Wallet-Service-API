from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from .models import Account
from .serializers import AccountSerializer, AmountSerializer, TransferSerializer


class AccountCreateView(generics.CreateAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer


class AccountBalanceView(APIView):
    def get(self, request, account_id):
        account = get_object_or_404(Account, pk=account_id)
        return Response({"account_id": account.pk, "balance_paise": account.balance_paise})


class AccountDepositView(APIView):
    def post(self, request, account_id):
        serializer = AmountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        amount = serializer.validated_data["amount_paise"]

        updated = Account.objects.filter(pk=account_id).update(
            balance_paise=F("balance_paise") + amount
        )
        if not updated:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        account = Account.objects.get(pk=account_id)
        return Response({"id": account.pk, "balance_paise": account.balance_paise})


class TransferView(APIView):
    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        from_id = data["from_account"]
        to_id = data["to_account"]
        amount = data["amount_paise"]

        with transaction.atomic():
            existing_ids = set(
                Account.objects.filter(pk__in=(from_id, to_id)).values_list("pk", flat=True)
            )
            if existing_ids != {from_id, to_id}:
                return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

            debited = Account.objects.filter(
                pk=from_id, balance_paise__gte=amount
            ).update(balance_paise=F("balance_paise") - amount)
            if not debited:
                return Response(
                    {"detail": "Insufficient funds"},
                    status=status.HTTP_409_CONFLICT,
                )

            Account.objects.filter(pk=to_id).update(
                balance_paise=F("balance_paise") + amount
            )
            balances = dict(
                Account.objects.filter(pk__in=(from_id, to_id)).values_list(
                    "pk", "balance_paise"
                )
            )

        return Response(
            {
                "from_account": {"id": from_id, "balance_paise": balances[from_id]},
                "to_account": {"id": to_id, "balance_paise": balances[to_id]},
            }
        )
