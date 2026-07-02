import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from utils.load import save_to_csv, save_to_google_sheets, save_to_postgresql, load


SAMPLE_DF = pd.DataFrame({
    "Title": ["T-shirt 2", "Hoodie 3"],
    "Price": [1634400.0, 7950080.0],
    "Rating": [3.9, 4.8],
    "Colors": [3, 3],
    "Size": ["M", "L"],
    "Gender": ["Women", "Unisex"],
    "Timestamp": ["2025-01-01T00:00:00", "2025-01-01T00:00:00"],
})


class TestSaveToCsv(unittest.TestCase):

    @patch("pandas.DataFrame.to_csv")
    def test_save_to_csv_called(self, mock_to_csv):
        save_to_csv(SAMPLE_DF, filename="test_output.csv")
        mock_to_csv.assert_called_once_with("test_output.csv", index=False)

    @patch("pandas.DataFrame.to_csv", side_effect=Exception("write error"))
    def test_save_to_csv_raises_on_error(self, mock_to_csv):
        with self.assertRaises(Exception):
            save_to_csv(SAMPLE_DF, filename="test_output.csv")


class TestSaveToGoogleSheets(unittest.TestCase):

    @patch("utils.load.build")
    @patch("utils.load.Credentials.from_service_account_file")
    def test_save_to_google_sheets_success(self, mock_creds, mock_build):
        mock_service = MagicMock()
        mock_build.return_value = mock_service

        mock_sheet = MagicMock()
        mock_service.spreadsheets.return_value = mock_sheet
        mock_sheet.values.return_value.clear.return_value.execute.return_value = {}
        mock_sheet.values.return_value.update.return_value.execute.return_value = {}

        save_to_google_sheets(
            SAMPLE_DF,
            spreadsheet_id="fake_id",
            sheet_name="products",
            service_account_file="fake.json",
        )

        mock_creds.assert_called_once()
        mock_build.assert_called_once()

    @patch("utils.load.Credentials.from_service_account_file",
           side_effect=FileNotFoundError("not found"))
    def test_save_to_google_sheets_file_not_found(self, mock_creds):
        with self.assertRaises(FileNotFoundError):
            save_to_google_sheets(
                SAMPLE_DF,
                spreadsheet_id="fake_id",
                sheet_name="products",
                service_account_file="nonexistent.json",
            )

    @patch("utils.load.build", side_effect=Exception("API error"))
    @patch("utils.load.Credentials.from_service_account_file")
    def test_save_to_google_sheets_api_error(self, mock_creds, mock_build):
        with self.assertRaises(Exception):
            save_to_google_sheets(
                SAMPLE_DF,
                spreadsheet_id="fake_id",
                sheet_name="products",
                service_account_file="fake.json",
            )


class TestSaveToPostgresql(unittest.TestCase):

    @patch("utils.load.pd.DataFrame.to_sql")
    @patch("utils.load.create_engine")
    def test_save_to_postgresql_success(self, mock_engine, mock_to_sql):
        mock_conn = MagicMock()
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)
        mock_engine.return_value.connect.return_value = mock_conn

        save_to_postgresql(SAMPLE_DF, db_url="postgresql://fake")
        mock_to_sql.assert_called_once()

    @patch("utils.load.create_engine", side_effect=Exception("connection failed"))
    def test_save_to_postgresql_raises_on_error(self, mock_engine):
        with self.assertRaises(Exception):
            save_to_postgresql(SAMPLE_DF, db_url="postgresql://fake")

    @patch("utils.load.pd.DataFrame.to_sql", side_effect=Exception("insert failed"))
    @patch("utils.load.create_engine")
    def test_save_to_postgresql_to_sql_error(self, mock_engine, mock_to_sql):
        mock_conn = MagicMock()
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)
        mock_engine.return_value.connect.return_value = mock_conn

        with self.assertRaises(Exception):
            save_to_postgresql(SAMPLE_DF, db_url="postgresql://fake")


class TestLoad(unittest.TestCase):

    @patch("utils.load.save_to_postgresql")
    @patch("utils.load.save_to_google_sheets")
    @patch("utils.load.save_to_csv")
    def test_load_calls_all_three(self, mock_csv, mock_gs, mock_pg):
        load(SAMPLE_DF)
        mock_csv.assert_called_once()
        mock_gs.assert_called_once()
        mock_pg.assert_called_once()

    @patch("utils.load.save_to_postgresql")
    @patch("utils.load.save_to_google_sheets")
    @patch("utils.load.save_to_csv", side_effect=Exception("CSV fail"))
    def test_load_continues_if_csv_fails(self, mock_csv, mock_gs, mock_pg):
        load(SAMPLE_DF)
        mock_gs.assert_called_once()
        mock_pg.assert_called_once()

    @patch("utils.load.save_to_postgresql", side_effect=Exception("PG fail"))
    @patch("utils.load.save_to_google_sheets")
    @patch("utils.load.save_to_csv")
    def test_load_continues_if_pg_fails(self, mock_csv, mock_gs, mock_pg):
        load(SAMPLE_DF)
        mock_csv.assert_called_once()
        mock_gs.assert_called_once()

    @patch("utils.load.save_to_postgresql")
    @patch("utils.load.save_to_google_sheets", side_effect=Exception("GS fail"))
    @patch("utils.load.save_to_csv")
    def test_load_continues_if_gs_fails(self, mock_csv, mock_gs, mock_pg):
        load(SAMPLE_DF)
        mock_csv.assert_called_once()
        mock_pg.assert_called_once()


if __name__ == "__main__":
    unittest.main()