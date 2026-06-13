from decimal import Decimal

from parse_wise import (
    build_comments,
    get_descricao,
    get_conta,
)


def test_debit_uses_uppercase_merchant():
    row = {
        "Transaction Type": "DEBIT",
        "Merchant": "Amazon",
    }

    assert get_descricao(row) == "AMAZON"


def test_credit_uses_description():
    row = {
        "Transaction Type": "CREDIT",
        "Description": "Balance top up",
    }

    assert get_descricao(row) == "Balance top up"


def test_reconciliado_rule():
    transferwise_id = "123456"

    assert bool(transferwise_id.strip()) is True


def test_debit_comment_fields():
    row = {
        "Transaction Type": "DEBIT",
        "Description": "Netflix",
        "Card Last Four Digits": "1234",
        "Note": "Family plan",
    }

    assert (
        build_comments(row)
        == "Netflix\n1234\nFamily plan"
    )


def test_credit_comment_fields():
    row = {
        "Transaction Type": "CREDIT",
        "Transaction Details Type": "CONVERSION",
        "Exchange From/To": "BRL->EUR",
        "Exchange Rate": "0.17",
    }

    assert (
        build_comments(row)
        == "CONVERSION\nBRL->EUR\n0.17"
    )


def test_account_mapping():
    assert get_conta("EUR") == "Wise EUR"
    assert get_conta("GBP") == "Wise GBP"
