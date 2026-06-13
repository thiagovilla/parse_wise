#!/usr/bin/env python3
from __future__ import annotations

import csv
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


@dataclass
class OutputTransaction:
    data: str
    descricao: str
    valor: str
    moeda: str
    conta: str
    id_externo: str
    reconciliado: bool
    comentarios: str
    taxa_de_cambio: str
    valor_brl: str


OUTPUT_FIELDS = [
    "data",
    "descricao",
    "valor",
    "moeda",
    "conta",
    "id_externo",
    "reconciliado",
    "comentarios",
    "taxa_de_cambio",
    "valor_brl",
]


def parse_wise_datetime(value: str) -> datetime:
    """Wise exports milliseconds sometimes."""
    formats = [
        "%d-%m-%Y %H:%M:%S.%f",
        "%d-%m-%Y %H:%M:%S",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass

    raise ValueError(
        f"Unsupported Wise date format: {value}"
    )


def parse_datetime(value: str) -> str:
    return parse_wise_datetime(value).isoformat()


def build_comments(row: dict[str, str]) -> str:
    if row.get("Transaction Type") == "DEBIT":
        fields = [
            row.get("Description", ""),
            row.get("Card Last Four Digits", ""),
            row.get("Note", ""),
        ]
    else:
        fields = [
            row.get("Transaction Details Type", ""),
            row.get("Exchange From/To", ""),
            row.get("Exchange Rate", ""),
        ]

    return "\n".join(
        field.strip()
        for field in fields
        if field and field.strip()
    )


def get_descricao(row: dict[str, str]) -> str:
    if row.get("Transaction Type") == "DEBIT":
        return row.get("Merchant", "").upper()

    return row.get("Description", "")


def get_conta(currency: str) -> str:
    return "Wise EUR" if currency == "EUR" else "Wise GBP"


def transform_row(
    row: dict[str, str],
    last_rates: dict[str, Decimal],
) -> OutputTransaction:
    currency = row.get("Currency", "").strip()

    exchange_rate = row.get("Exchange Rate", "").strip()

    if exchange_rate:
        last_rates[currency] = Decimal(exchange_rate)

    taxa = last_rates.get(currency)

    amount = Decimal(row["Amount"])

    valor_brl = ""
    if taxa:
        valor_brl = str(
            (amount / taxa).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )
        )

    return OutputTransaction(
        data=parse_datetime(row["Date Time"]),
        descricao=get_descricao(row),
        valor=row["Amount"],
        moeda=currency,
        conta=get_conta(currency),
        id_externo=row.get("TransferWise ID", ""),
        reconciliado=bool(
            row.get("TransferWise ID", "").strip()
        ),
        comentarios=build_comments(row),
        taxa_de_cambio=str(taxa) if taxa else "",
        valor_brl=valor_brl,
    )


def parse_wise(
    input_file: str,
    output_file: str | None = None,
) -> str:
    if output_file is None:
        path = Path(input_file)
        output_file = str(
            path.with_name(
                f"{path.stem}_convertido{path.suffix}"
            )
        )

    with open(
        input_file,
        newline="",
        encoding="utf-8-sig",
    ) as file:
        rows = list(csv.DictReader(file))

    rows.sort(
        key=lambda row: parse_wise_datetime(
            row["Date Time"]
        )
    )

    last_rates: dict[str, Decimal] = {}

    output_rows = [
        asdict(transform_row(row, last_rates))
        for row in rows
    ]

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=OUTPUT_FIELDS,
        )
        writer.writeheader()
        writer.writerows(output_rows)

    return output_file


def main() -> None:
    if len(sys.argv) < 2:
        print(
            "Usage: python parse_wise.py input.csv [output.csv]"
        )
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = (
        sys.argv[2]
        if len(sys.argv) > 2
        else None
    )

    generated = parse_wise(
        input_file,
        output_file,
    )

    print(f"Generated: {generated}")


if __name__ == "__main__":
    main()
