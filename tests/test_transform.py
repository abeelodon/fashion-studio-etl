import unittest
from unittest.mock import patch
import pandas as pd
from utils.transform import (
    create_dataframe,
    clean_price,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    remove_invalid_rows,
    remove_nulls,
    remove_duplicates,
    fix_dtypes,
    transform,
)


SAMPLE_PRODUCTS = [
    {"Title": "T-shirt 2", "Price": "102.15", "Rating": "3.9 / 5",
     "Colors": "3 Colors", "Size": "Size: M", "Gender": "Gender: Women",
     "Timestamp": "2025-01-01T00:00:00"},
    {"Title": "Hoodie 3", "Price": "496.88", "Rating": "4.8 / 5",
     "Colors": "3 Colors", "Size": "Size: L", "Gender": "Gender: Unisex",
     "Timestamp": "2025-01-01T00:00:00"},
    {"Title": "Unknown Product", "Price": "100.00", "Rating": "3.0 / 5",
     "Colors": "3 Colors", "Size": "Size: M", "Gender": "Gender: Men",
     "Timestamp": "2025-01-01T00:00:00"},
    {"Title": "Jacket 4", "Price": None, "Rating": "Invalid Rating / 5",
     "Colors": "3 Colors", "Size": "Size: S", "Gender": "Gender: Unisex",
     "Timestamp": "2025-01-01T00:00:00"},
]


class TestCreateDataframe(unittest.TestCase):

    def test_returns_dataframe(self):
        df = create_dataframe(SAMPLE_PRODUCTS)
        self.assertIsInstance(df, pd.DataFrame)

    def test_correct_columns(self):
        df = create_dataframe(SAMPLE_PRODUCTS)
        for col in ["Title", "Price", "Rating", "Colors", "Size", "Gender", "Timestamp"]:
            self.assertIn(col, df.columns)

    def test_empty_list_returns_none(self):
        result = create_dataframe([])
        self.assertIsNone(result)

    def test_none_input_returns_none(self):
        result = create_dataframe(None)
        self.assertIsNone(result)


class TestCleanPrice(unittest.TestCase):

    def setUp(self):
        self.df = pd.DataFrame({"Price": ["102.15", "496.88"]})

    def test_price_converted_to_float(self):
        df = clean_price(self.df.copy())
        self.assertEqual(df["Price"].dtype, float)

    def test_price_multiplied_by_exchange_rate(self):
        df = clean_price(self.df.copy())
        self.assertAlmostEqual(df["Price"].iloc[0], 102.15 * 16000, places=0)

    def test_clean_price_exception_returns_df(self):
        df = pd.DataFrame({"Price": ["102.15"]})
        with patch("utils.transform.pd.to_numeric", side_effect=Exception("err")):
            result = clean_price(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestCleanRating(unittest.TestCase):

    def test_rating_extracted_as_float(self):
        df = pd.DataFrame({"Rating": ["4.5 / 5", "3.9 / 5"]})
        df = clean_rating(df)
        self.assertEqual(df["Rating"].dtype, float)
        self.assertAlmostEqual(df["Rating"].iloc[0], 4.5)

    def test_invalid_rating_string_extracts_number(self):
        df = pd.DataFrame({"Rating": ["Invalid Rating / 5"]})
        df = clean_rating(df)
        self.assertEqual(df["Rating"].dtype, float)
        self.assertAlmostEqual(df["Rating"].iloc[0], 5.0)

    def test_clean_rating_exception_returns_df(self):
        df = pd.DataFrame({"WrongCol": [1]})
        result = clean_rating(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestCleanColors(unittest.TestCase):

    def test_colors_extracted_as_int(self):
        df = pd.DataFrame({"Colors": ["3 Colors", "2 Colors"]})
        df = clean_colors(df)
        self.assertEqual(int(df["Colors"].iloc[0]), 3)
        self.assertEqual(int(df["Colors"].iloc[1]), 2)

    def test_clean_colors_exception_returns_df(self):
        df = pd.DataFrame({"WrongCol": [1]})
        result = clean_colors(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestCleanSize(unittest.TestCase):

    def test_size_prefix_removed(self):
        df = pd.DataFrame({"Size": ["Size: M", "Size: L"]})
        df = clean_size(df)
        self.assertEqual(df["Size"].iloc[0], "M")
        self.assertEqual(df["Size"].iloc[1], "L")

    def test_clean_size_exception_returns_df(self):
        df = pd.DataFrame({"WrongCol": [1]})
        result = clean_size(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestCleanGender(unittest.TestCase):

    def test_gender_prefix_removed(self):
        df = pd.DataFrame({"Gender": ["Gender: Men", "Gender: Women"]})
        df = clean_gender(df)
        self.assertEqual(df["Gender"].iloc[0], "Men")
        self.assertEqual(df["Gender"].iloc[1], "Women")

    def test_clean_gender_exception_returns_df(self):
        df = pd.DataFrame({"WrongCol": [1]})
        result = clean_gender(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestRemoveInvalidRows(unittest.TestCase):

    def test_unknown_product_removed(self):
        df = create_dataframe(SAMPLE_PRODUCTS)
        df = remove_invalid_rows(df)
        self.assertNotIn("Unknown Product", df["Title"].values)

    def test_none_price_removed(self):
        df = create_dataframe(SAMPLE_PRODUCTS)
        df = remove_invalid_rows(df)
        self.assertFalse(df["Price"].isna().any())

    def test_remove_invalid_rows_exception_returns_df(self):
        with patch("utils.transform.DIRTY_PATTERNS", new=None):
            result = remove_invalid_rows(pd.DataFrame({"Title": ["A"]}))
        self.assertIsInstance(result, pd.DataFrame)


class TestRemoveNulls(unittest.TestCase):

    def test_no_nulls_after_removal(self):
        df = pd.DataFrame({
            "Title": ["A", None],
            "Price": [100.0, 200.0],
        })
        df = remove_nulls(df)
        self.assertEqual(len(df), 1)

    def test_remove_nulls_exception_returns_df(self):
        df = pd.DataFrame({"Title": ["A"]})
        with patch.object(pd.DataFrame, "dropna", side_effect=Exception("err")):
            result = remove_nulls(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestRemoveDuplicates(unittest.TestCase):

    def test_duplicates_removed(self):
        df = pd.DataFrame({
            "Title": ["A", "A"],
            "Price": [100.0, 100.0],
        })
        df = remove_duplicates(df)
        self.assertEqual(len(df), 1)

    def test_remove_duplicates_exception_returns_df(self):
        df = pd.DataFrame({"Title": ["A"]})
        with patch.object(pd.DataFrame, "drop_duplicates", side_effect=Exception("err")):
            result = remove_duplicates(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestFixDtypes(unittest.TestCase):

    def test_dtypes_correct(self):
        df = pd.DataFrame({
            "Title": ["T-shirt"],
            "Price": [1634400.0],
            "Rating": [3.9],
            "Colors": [3],
            "Size": ["M"],
            "Gender": ["Women"],
            "Timestamp": ["2025-01-01T00:00:00"],
        })
        df = fix_dtypes(df)
        self.assertEqual(df["Price"].dtype, float)
        self.assertEqual(df["Rating"].dtype, float)
        self.assertEqual(df["Colors"].dtype, int)
        self.assertEqual(df["Size"].dtype, object)
        self.assertEqual(df["Gender"].dtype, object)

    def test_fix_dtypes_exception_returns_df(self):
        df = pd.DataFrame({"WrongCol": [1]})
        result = fix_dtypes(df)
        self.assertIsInstance(result, pd.DataFrame)


class TestTransform(unittest.TestCase):

    def test_transform_returns_dataframe(self):
        result = transform(SAMPLE_PRODUCTS)
        self.assertIsInstance(result, pd.DataFrame)

    def test_transform_removes_invalid(self):
        result = transform(SAMPLE_PRODUCTS)
        self.assertNotIn("Unknown Product", result["Title"].values)

    def test_transform_no_nulls(self):
        result = transform(SAMPLE_PRODUCTS)
        self.assertFalse(result.isnull().any().any())

    def test_transform_price_in_idr(self):
        result = transform(SAMPLE_PRODUCTS)
        self.assertTrue((result["Price"] > 1000).all())

    def test_transform_empty_returns_none(self):
        result = transform([])
        self.assertIsNone(result)

    def test_transform_none_input_returns_none(self):
        result = transform(None)
        self.assertIsNone(result)

    def test_transform_exception_returns_none(self):
        with patch("utils.transform.create_dataframe", side_effect=Exception("err")):
            result = transform(SAMPLE_PRODUCTS)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()