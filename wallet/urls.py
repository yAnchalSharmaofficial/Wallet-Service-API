from django.urls import path

from .views import AccountBalanceView, AccountCreateView, AccountDepositView, TransferView


urlpatterns = [
    path("accounts/", AccountCreateView.as_view(), name="account-create"),
    path("accounts/<int:account_id>/balance/", AccountBalanceView.as_view(), name="account-balance"),
    path("accounts/<int:account_id>/deposit/", AccountDepositView.as_view(), name="account-deposit"),
    path("transfers/", TransferView.as_view(), name="transfer"),
]
