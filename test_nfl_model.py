
import json
from pathlib import Path
import unittest


class TestNFLModelNotebook(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        notebook_path = Path(__file__).parent / "nfl_model.ipynb"

        with notebook_path.open("r", encoding="utf-8") as file:
            cls.notebook = json.load(file)

        cls.code = "\n".join(
            "".join(cell.get("source", []))
            for cell in cls.notebook["cells"]
            if cell.get("cell_type") == "code"
        )

    def test_notebook_has_code_cells(self):
        self.assertTrue(self.code.strip())

    def test_qb_model_is_defined(self):
        self.assertIn("xgb_model_qb", self.code)
        self.assertIn("feature_columns_qb", self.code)

    def test_evaluation_probabilities_are_present(self):
        self.assertIn("xgb_home_probability", self.code)
        self.assertIn("vegas_home_probability", self.code)
        self.assertIn("home_win", self.code)


if __name__ == "__main__":
    unittest.main()
