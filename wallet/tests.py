from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .models import Account


class WalletTransferTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.sender = Account.objects.create()
        self.recipient = Account.objects.create()

    def deposit(self, account, amount):
        return self.client.post(
            f"/api/accounts/{account.pk}/deposit/",
            {"amount_paise": amount},
            format="json",
        )

    def transfer(self, amount):
        return self.client.post(
            "/api/transfers/",
            {
                "from_account": self.sender.pk,
                "to_account": self.recipient.pk,
                "amount_paise": amount,
            },
            format="json",
        )

    def test_successful_transfer(self):
        deposit_response = self.deposit(self.sender, 1000)
        self.assertEqual(deposit_response.status_code, status.HTTP_200_OK)

        response = self.transfer(300)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.sender.refresh_from_db()
        self.recipient.refresh_from_db()
        self.assertEqual(self.sender.balance_paise, 700)
        self.assertEqual(self.recipient.balance_paise, 300)

    def test_transfer_with_insufficient_funds_is_refused(self):
        self.deposit(self.sender, 100)

        response = self.transfer(500)

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data, {"detail": "Insufficient funds"})
        self.sender.refresh_from_db()
        self.recipient.refresh_from_db()
        self.assertEqual(self.sender.balance_paise, 100)
        self.assertEqual(self.recipient.balance_paise, 0)
