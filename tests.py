import unittest
import os
import re
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


class TestGetFiles(unittest.TestCase):
    def setUp(self):
        self.get_files_info = get_files_info

    def test_current_dir(self):
        result = self.get_files_info("calculator", ".")
        print(result)

        # Replace file sizes with 666 for consistent comparison
        def normalize_file_sizes(text: str):
            return re.sub(r"file_size=\d+", "file_size=666", text)

        target: str = "Result for current directory:\n- README.md: file_size=719 bytes, is_dir=False\n- lorem.txt: file_size=719 bytes, is_dir=False\n- main.py: file_size=719 bytes, is_dir=False\n- tests.py: file_size=1331 bytes, is_dir=False\n- pkg: file_size=44 bytes, is_dir=True"

        result_normalized = normalize_file_sizes(result)
        target_normalized = normalize_file_sizes(target)

        self.assertEqual(first=result_normalized, second=target_normalized)

    def test_pkg_dir(self):
        result = self.get_files_info("calculator", "pkg")
        print(result)

        # Replace file sizes with 666 for consistent comparison
        def normalize_file_sizes(text: str):
            return re.sub(r"file_size=\d+", "file_size=666", text)

        target: str = "Result for 'pkg' directory:\n- calculator.py: file_size=719 bytes, is_dir=False\n- render.py: file_size=1331 bytes, is_dir=False"

        result_normalized = normalize_file_sizes(result)
        target_normalized = normalize_file_sizes(target)

        self.assertEqual(first=result_normalized, second=target_normalized)

    def test_bin_dir(self):
        result = self.get_files_info("calculator", "/bin")
        print(result)

        # Replace file sizes with 666 for consistent comparison
        def normalize_file_sizes(text: str):
            return re.sub(r"file_size=\d+", "file_size=666", text)

        target: str = """Result for '/bin' directory:\nError: Cannot list "/bin" as it is outside the permitted working directory"""

        result_normalized = normalize_file_sizes(result)
        target_normalized = normalize_file_sizes(target)

        self.assertEqual(first=result_normalized, second=target_normalized)

    def test_parent_dir(self):
        result = self.get_files_info("calculator", "../")
        print(result)

        # Replace file sizes with 666 for consistent comparison
        def normalize_file_sizes(text: str):
            return re.sub(r"file_size=\d+", "file_size=666", text)

        target: str = """Result for '../' directory:\nError: Cannot list "../" as it is outside the permitted working directory"""

        result_normalized = normalize_file_sizes(result)
        target_normalized = normalize_file_sizes(target)

        self.assertEqual(first=result_normalized, second=target_normalized)


class TestFileContent(unittest.TestCase):
    def setUp(self):
        self.get_file_content = get_file_content

    def test_main(self):
        result = self.get_file_content("calculator", "main.py")
        print(result)
        self.assertTrue(not result.startswith("Error:"))

    def test_calc(self):
        result = self.get_file_content("calculator", "pkg/calculator.py")
        print(result)
        self.assertTrue(not result.startswith("Error:"))

    def test_bin_cat(self):
        result = self.get_file_content("calculator", "/bin/cat")
        print(result)
        self.assertTrue(result.startswith("Error:"))

    def test_does_not_exist(self):
        result = self.get_file_content("calculator", "pkg/does_not_exist.txt")
        print(result)
        self.assertTrue(result.startswith("Error:"))


class TestWriteFile(unittest.TestCase):
    def setUp(self):
        self.write_file = write_file

    def test_lorem(self):
        target_content = "wait, this isn't lorem ipsum"
        result = self.write_file("calculator", "lorem.txt", target_content)
        print(result)
        new_file_path = os.path.abspath(
            os.path.join(os.path.abspath("calculator"), "lorem.txt")
        )
        # check file content
        with open(new_file_path, "r") as f:
            content = f.read()
            self.assertTrue(content == target_content)

    def test_more_lorem(self):
        target_content = "lorem ipsum dolor sit amet"
        result = self.write_file("calculator", "pkg/morelorem.txt", target_content)
        print(result)
        new_file_path = os.path.abspath(
            os.path.join(os.path.abspath("calculator"), "pkg/morelorem.txt")
        )
        with open(new_file_path, "r") as f:
            content = f.read()
            self.assertTrue(content == target_content)
        os.remove(new_file_path)

    def test_error(self):
        result = self.write_file(
            "calculator", "/tmp/temp.txt", "this should not be allowed"
        )
        print(result)
        self.assertTrue(result.startswith("Error:"))


class TestExecuteFile(unittest.TestCase):
    def setUp(self):
        self.run_python_file = run_python_file

    def test_no_args(self):
        result = self.run_python_file("calculator", "main.py")
        print(result)
        self.assertTrue("Usage:" in result)

    def test_calc(self):
        result = self.run_python_file("calculator", "main.py", ["3 + 5"])
        print(result)
        self.assertTrue("8" in result)

    def test_tests(self):
        result = self.run_python_file("calculator", "tests.py")
        print(result)
        self.assertTrue("tests in " in result)

    def test_wrong_dir(self):
        result = self.run_python_file("calculator", "../main.py")
        print(result)
        self.assertTrue(result.startswith("Error:"))

    def test_nonexistent(self):
        result = self.run_python_file("calculator", "nonexistent.py")
        print(result)
        self.assertTrue(result.startswith("Error:"))


if __name__ == "__main__":
    _ = unittest.main()
