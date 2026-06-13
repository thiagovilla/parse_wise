# Wise CSV Converter

Converts a Wise account statement CSV into the format required by my personal finance system.

## Features

- No pandas
- No external runtime dependencies
- Uses dataclasses
- Handles EUR and GBP accounts
- Carries forward exchange rates when missing
- Generates a new CSV file
- Includes lightweight tests

---

## Usage

Generate a converted file:

```bash
python parse_wise.py statement.csv
```

Output:

```text
statement_convertido.csv
```

Custom output:

```bash
python parse_wise.py statement.csv output.csv
```

---

## Mapping Rules

### Data

Source:

```text
Date Time
```

Output:

```text
ISO-8601 datetime
```

Example:

```text
2026-05-15 13:22:01
```

becomes

```text
2026-05-15T13:22:01
```

---

### Descrição

If:

```text
Transaction Type = DEBIT
```

Use:

```text
Merchant.upper()
```

Otherwise:

```text
Description
```

---

### Valor

Source:

```text
Amount
```

Sign is preserved.

---

### Moeda

Source:

```text
Currency
```

---

### Conta

Mapping:

```text
EUR -> Wise EUR
anything else -> Wise GBP
```

---

### ID externo

Source:

```text
TransferWise ID
```

---

### Reconciliado

True when:

```text
TransferWise ID is not blank
```

---

### Comentários

For DEBIT:

```text
Description
Card Last Four Digits
Note
```

joined with line breaks.

For everything else:

```text
Transaction Details Type
Exchange From/To
Exchange Rate
```

joined with line breaks.

Empty fields are skipped.

---

### Taxa de câmbio

Uses the latest exchange rate seen previously for the same currency.

Assumption:

```text
Exchange Rate = BRL -> Currency
```

Example:

```text
0.17
```

means:

```text
1 BRL = 0.17 EUR
```

No inversion is performed.

---

### Valor em BRL

Formula:

```text
Amount / Taxa de câmbio
```

---

## Running Tests

Install:

```bash
pip install -r requirements.txt
```

Run:

```bash
pytest
```

---

## Future Improvements

- Better support for additional currencies
- More robust account mapping
- CLI flags
- Logging
- CSV schema validation
