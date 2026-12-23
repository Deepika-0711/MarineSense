"""Unit tests for the Phase 8.2 NOAA NERRS ingestion pipeline."""

import unittest

import pandas as pd

from src.data_pipeline.config import DataIngestionError, IngestionConfig, REQUIRED_COLUMNS
from src.data_pipeline.ingest import ingest_dataframe, ingest_year
from src.data_pipeline.validation import (
    normalize_and_validate_columns,
    normalize_station_code,
)


def _make_valid_raw_df(rows: list[dict[str, str]] | None = None, include_trailing: bool = True) -> pd.DataFrame:
    """Build a minimal raw CDMO-shaped DataFrame (all strings, matching load_raw_noaa_csv)."""
    if rows is None:
        rows = [
            {
                "DateTimeStamp": "07/01/2023 0:00",
                "Temp": "28.5",
                "F_Temp": "<0> ",
                "Sal": "24.1",
                "F_Sal": "<1> [SPC]",
                "pH": "8.0",
                "F_pH": "<5> [CSM]",
                "DO_mgl": "6.4",
                "F_DO_mgl": "<-3> [SSM]",
                "Turb": "",
                "F_Turb": "<-2> ",
            },
            {
                "DateTimeStamp": "07/01/2023 0:15",
                "Temp": "28.4",
                "F_Temp": "<0> ",
                "Sal": "24.2",
                "F_Sal": "<0> ",
                "pH": "8.1",
                "F_pH": "<0> ",
                "DO_mgl": "6.5",
                "F_DO_mgl": "<0> (CDA)",
                "Turb": "12",
                "F_Turb": "<0> (CSM)",
            },
        ]

    base_records = []
    for r in rows:
        rec = {col: "" for col in REQUIRED_COLUMNS}
        rec.update(
            {
                "StationCode": "apacpwq  ",
                "isSWMP": "P",
                "Historical": "1",
                "ProvisionalPlus": "1",
                "F_Record": "",
                "SpCond": "38.0",
                "F_SpCond": "<0> ",
                "DO_Pct": "95.0",
                "F_DO_Pct": "<0> ",
                "Depth": "",
                "F_Depth": "<-1> ",
                "cDepth": "",
                "F_cDepth": "<-1> ",
                "Level": "0.35",
                "F_Level": "<0> ",
                "cLevel": "0.31",
                "F_cLevel": "<3> ",
                "ChlFluor": "",
                "F_ChlFluor": "<-1> ",
            }
        )
        rec.update(r)
        if include_trailing:
            rec["Unnamed: 30"] = ""
        base_records.append(rec)

    return pd.DataFrame(base_records, dtype=str)


class TestNOAAIngestion(unittest.TestCase):
    def test_trailing_whitespace_normalization(self) -> None:
        raw = _make_valid_raw_df()
        raw = raw.rename(columns={"Temp": " Temp  ", "StationCode": " StationCode "})
        norm, dropped = normalize_and_validate_columns(raw)
        self.assertIn("Temp", norm.columns)
        self.assertIn("StationCode", norm.columns)
        self.assertEqual(dropped, ["Unnamed: 30"])

        norm_st, raw_codes = normalize_station_code(norm, expected_station="apacpwq")
        self.assertEqual(raw_codes, ["apacpwq  "])
        self.assertEqual(norm_st["StationCode"].unique().tolist(), ["apacpwq"])

    def test_empty_trailing_column_removed_and_non_empty_rejected(self) -> None:
        raw_empty = _make_valid_raw_df(include_trailing=True)
        cleaned, dropped = normalize_and_validate_columns(raw_empty)
        self.assertEqual(dropped, ["Unnamed: 30"])
        self.assertNotIn("Unnamed: 30", cleaned.columns)

        raw_non_empty = _make_valid_raw_df(include_trailing=True)
        raw_non_empty.loc[0, "Unnamed: 30"] = "unexpected_data"
        with self.assertRaises(DataIngestionError):
            normalize_and_validate_columns(raw_non_empty)

    def test_timestamp_fixed_est_no_dst_and_year_rollover(self) -> None:
        # July dates in America/New_York would be EDT (-04:00); fixed EST must stay -05:00!
        raw = _make_valid_raw_df()
        out, _ = ingest_dataframe(raw, expected_year=2023)
        self.assertEqual(out.loc[0, "DateTimeStamp"], "07/01/2023 0:00")
        self.assertEqual(out.loc[0, "timestamp_est"], "2023-07-01T00:00:00-05:00")
        self.assertEqual(out.loc[0, "timestamp_utc"], "2023-07-01T05:00:00+00:00")

        # Dec 31 23:45 EST rolls to Jan 1 04:45 UTC next year — must still pass expected_year=2023!
        raw_nye = _make_valid_raw_df(
            rows=[
                {
                    "DateTimeStamp": "12/31/2023 23:30",
                    "Temp": "14.0", "F_Temp": "<0>", "Sal": "25.0", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "9.0", "F_DO_mgl": "<0>",
                    "Turb": "5", "F_Turb": "<0>",
                },
                {
                    "DateTimeStamp": "12/31/2023 23:45",
                    "Temp": "14.1", "F_Temp": "<0>", "Sal": "25.1", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "9.0", "F_DO_mgl": "<0>",
                    "Turb": "5", "F_Turb": "<0>",
                },
            ]
        )
        out_nye, _ = ingest_dataframe(raw_nye, expected_year=2023)
        self.assertEqual(out_nye.loc[1, "timestamp_est"], "2023-12-31T23:45:00-05:00")
        self.assertEqual(out_nye.loc[1, "timestamp_utc"], "2024-01-01T04:45:00+00:00")

    def test_duplicate_timestamp_detection(self) -> None:
        raw = _make_valid_raw_df(
            rows=[
                {
                    "DateTimeStamp": "07/01/2023 0:00",
                    "Temp": "28.5", "F_Temp": "<0>", "Sal": "24.1", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "6.4", "F_DO_mgl": "<0>",
                    "Turb": "10", "F_Turb": "<0>",
                },
                {
                    "DateTimeStamp": "07/01/2023 0:00",
                    "Temp": "28.4", "F_Temp": "<0>", "Sal": "24.2", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "6.5", "F_DO_mgl": "<0>",
                    "Turb": "11", "F_Turb": "<0>",
                },
            ]
        )
        with self.assertRaises(DataIngestionError) as ctx:
            ingest_dataframe(raw, expected_year=2023)
        self.assertIn("duplicate", str(ctx.exception).lower())

    def test_invalid_schema_station_and_type_detection(self) -> None:
        raw_missing_col = _make_valid_raw_df().drop(columns=["DO_mgl"])
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_missing_col, expected_year=2023)

        raw_bad_station = _make_valid_raw_df()
        raw_bad_station["StationCode"] = "grbgbwq"
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_bad_station, expected_year=2023)

        raw_bad_type = _make_valid_raw_df()
        raw_bad_type["isSWMP"] = "S"
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_bad_type, expected_year=2023)

        raw_bad_num = _make_valid_raw_df()
        raw_bad_num.loc[0, "Temp"] = "CORRUPT"
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_bad_num, expected_year=2023)

    def test_year_validation_and_provisional_guard(self) -> None:
        raw = _make_valid_raw_df()
        with self.assertRaises(DataIngestionError) as ctx:
            ingest_dataframe(raw, expected_year=2024)
        self.assertIn("year mismatch", str(ctx.exception).lower())

        with self.assertRaises(DataIngestionError):
            ingest_year(2025, config=IngestionConfig(allow_provisional=False))

    def test_raw_qc_flags_and_rows_preserved_without_filtering(self) -> None:
        raw = _make_valid_raw_df()
        out, _ = ingest_dataframe(raw, expected_year=2023)
        # Zero rows dropped (even missing Turb and <-3> DO_mgl).
        self.assertEqual(len(out), 2)
        self.assertTrue(pd.isna(out.loc[0, "Turb"]))
        self.assertEqual(out.loc[0, "F_Temp"], "<0> ")
        self.assertEqual(out.loc[0, "F_Sal"], "<1> [SPC]")
        self.assertEqual(out.loc[0, "F_pH"], "<5> [CSM]")
        self.assertEqual(out.loc[0, "F_DO_mgl"], "<-3> [SSM]")
        self.assertEqual(out.loc[0, "F_Turb"], "<-2> ")
        self.assertEqual(out.loc[1, "F_DO_mgl"], "<0> (CDA)")
        self.assertEqual(out.loc[1, "F_Turb"], "<0> (CSM)")

    def test_non_15_min_interval_and_out_of_order_rejected(self) -> None:
        raw_gap = _make_valid_raw_df(
            rows=[
                {
                    "DateTimeStamp": "07/01/2023 0:00",
                    "Temp": "28.5", "F_Temp": "<0>", "Sal": "24.1", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "6.4", "F_DO_mgl": "<0>",
                    "Turb": "10", "F_Turb": "<0>",
                },
                {
                    "DateTimeStamp": "07/01/2023 0:30",
                    "Temp": "28.4", "F_Temp": "<0>", "Sal": "24.2", "F_Sal": "<0>",
                    "pH": "8.0", "F_pH": "<0>", "DO_mgl": "6.5", "F_DO_mgl": "<0>",
                    "Turb": "11", "F_Turb": "<0>",
                },
            ]
        )
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_gap, expected_year=2023)

        raw_ooo = raw_gap.iloc[[1, 0]].reset_index(drop=True)
        with self.assertRaises(DataIngestionError):
            ingest_dataframe(raw_ooo, expected_year=2023)


if __name__ == "__main__":
    unittest.main()
