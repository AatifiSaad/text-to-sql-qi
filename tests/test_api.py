import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class TextToSQLTests(unittest.TestCase):
    def check_answer(self, question, expected_rows):
        request = Request(
            "http://127.0.0.1:8000/ask",
            data=json.dumps({"question": question}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=240) as response:
                answer = json.load(response)
        except HTTPError as error:
            self.fail(
                f"API returned {error.code}: "
                f"{error.read().decode('utf-8')}"
            )

        # Compare values while allowing different column labels and order.
        actual = [
            sorted(row.values(), key=str)
            for row in answer["results"]
        ]
        expected = [
            sorted(row, key=str)
            for row in expected_rows
        ]

        self.assertCountEqual(
            actual,
            expected,
            msg=f"Unexpected answer. SQL: {answer['generated_sql']}",
        )

    def test_austin_customers(self):
        self.check_answer(
            "Return only the names of customers who live in Austin.",
            [["Ben"]],
        )

    def test_denver_count(self):
        self.check_answer(
            "How many customers live in Denver?",
            [[2]],
        )

    def test_aisha_purchases(self):
        self.check_answer(
            "What products did Aisha buy, and how many of each? "
            "Return only product name and total quantity.",
            [["Keyboard", 1], ["Mouse", 2]],
        )

    def test_customer_spending(self):
        self.check_answer(
            "How much has each customer spent in dollars? "
            "Return only customer name and total spent.",
            [["Aisha", 100], ["Ben", 200], ["Carlos", 25]],
        )
    def test_total_mice(self):
        self.check_answer(
            "How many mice were purchased in total?",
            [[3]],
        )
    def test_customer_with_no_mouse_purchases(self):
        self.check_answer(
            "How many Mouse units did Ben purchase?",
            [[0]],
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)