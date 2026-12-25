# Python-Skript: EquatePlus CSV → Zielformat

import re
from pathlib import Path

import pandas as pd

INPUT_FILE_PATTERN = re.compile(
    r"Transfer (?P<datestamp>\d{4}-\d{2}-\d{2}) Equateplus\.csv"
)


def convert_file(input_file: Path) -> Path:
    match = INPUT_FILE_PATTERN.fullmatch(input_file.name)
    if match is None:
        raise ValueError(f'Ungültiger Dateiname: {input_file.name}')

    datestamp = match.group('datestamp')
    output_file = input_file.with_name(f'Transfer {datestamp} Captrader.csv')

    # EquatePlus verwendet Semikolon und deutsche Dezimalwerte
    src = pd.read_csv(
        input_file,
        sep=';',
        decimal=',',
        encoding='utf-8-sig'
    )

    # Spalten ins Zielformat umwandeln
    result = pd.DataFrame()

    # Zielstruktur laut Sample_TransferDates.csv
    result['Data Discriminator'] = 'Lot'
    result['Entry ID'] = ''
    result['Symbol'] = 'IBM'
    result['Currency'] = 'USD'

    # Quantity übernehmen
    result['Quantity'] = src['Quantity']

    # Datum von DD.MM.YYYY -> YYYY-MM-DD
    result['Acquisition Date'] = pd.to_datetime(
        src['Allocation date'],
        format='%d.%m.%Y'
    ).dt.strftime('%Y-%m-%d')

    # Cost basis numerisch sicherstellen
    cost_basis_column = (
        'Cost basis' if 'Cost basis' in src.columns else 'Acquisition cost'
    )
    result['TotalCost'] = (
        src[cost_basis_column] * src['Quantity']
    ).round(6)

    # Editable Spalte
    result['Data Discriminator'] = 'Lot'
    result['Symbol'] = 'IBM'
    result['Currency'] = 'USD'
    result['Editable'] = 'Y'

    # CSV im gewünschten Format speichern
    result.to_csv(
        output_file,
        index=False,
        quoting=1,
        header=['Data Discriminator','Entry ID','Symbol','Currency','Quantity','Acquisition Date','TotalCost','Editable']
    )

    print(f'Konvertierung abgeschlossen: {output_file.name}')
    return output_file


def main() -> None:
    input_files = sorted(
        path
        for path in Path.cwd().iterdir()
        if path.is_file() and INPUT_FILE_PATTERN.fullmatch(path.name)
    )
    if not input_files:
        raise FileNotFoundError(
            'Keine EquatePlus-Dateien im Format '
            '"Transfer YYYY-MM-DD Equateplus.csv" gefunden.'
        )

    for input_file in input_files:
        convert_file(input_file)


if __name__ == '__main__':
    main()
