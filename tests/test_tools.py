import unittest
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


class TestCompanyDocuments(unittest.TestCase):

    def test_data_folder_exists(self):
        """確認企業文件資料夾存在"""
        self.assertTrue(DATA_DIR.is_dir())

    def test_three_documents_exist(self):
        """確認三份企業文件存在"""
        expected_files = [
            "it_security_policy.txt",
            "leave_policy.txt",
            "travel_expense_policy.txt"
        ]

        for filename in expected_files:
            with self.subTest(filename=filename):
                self.assertTrue(
                    (DATA_DIR / filename).is_file()
                )

    def test_documents_not_empty(self):
        """確認企業文件不是空白"""
        for file_path in DATA_DIR.glob("*.txt"):
            with self.subTest(filename=file_path.name):
                content = file_path.read_text(encoding="utf-8")
                self.assertTrue(content.strip())


if __name__ == "__main__":
    unittest.main()