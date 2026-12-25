import pandas as pd
import pytest

from transfer_computershare_equateplus import convert


def test_main_converts_each_matching_input_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for datestamp, cost_column in (
        ('2026-05-21', 'Acquisition cost'),
        ('2026-06-09', 'Cost basis')
    ):
        source = (
            f'Quantity;Allocation date;{cost_column}\n'
            '2;15.12.2026;1,123456789\n'
            '3;16.12.2026;1,000000333\n'
        )
        (tmp_path / f'Transfer {datestamp} Equateplus.csv').write_text(
            source,
            encoding='utf-8'
        )
    (tmp_path / 'Transfer backup Equateplus.csv').write_text(
        source,
        encoding='utf-8'
    )

    convert.main()

    for datestamp in ('2026-05-21', '2026-06-09'):
        output = pd.read_csv(tmp_path / f'Transfer {datestamp} Captrader.csv')
        assert output['TotalCost'].tolist() == [2.246914, 3.000001]
        assert output['Acquisition Date'].tolist() == ['2026-12-15', '2026-12-16']
    assert not (tmp_path / 'Transfer backup Captrader.csv').exists()


def test_main_fails_when_no_matching_input_files_exist(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError, match='Keine EquatePlus-Dateien'):
        convert.main()
