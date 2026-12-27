import math
import unittest

from engine.gpa_engine import GPAEngine


class PercentageToGradeTests(unittest.TestCase):
    def test_rejects_nonfinite_percentages(self):
        for percentage in (math.nan, math.inf, -math.inf):
            with self.subTest(percentage=percentage), self.assertRaises(ValueError):
                GPAEngine.percentage_to_grade(percentage)

    def test_finite_boundaries_and_rounding(self):
        for percentage, expected in (
            (0.0, ("F", 0.0)),
            (49.99, ("F", 0.0)),
            (50.0, ("D", 1.0)),
            (84.99, ("A-", 3.66)),
            (84.999, ("A", 4.0)),
            (85.0, ("A", 4.0)),
            (100.0, ("A", 4.0)),
        ):
            with self.subTest(percentage=percentage):
                self.assertEqual(GPAEngine.percentage_to_grade(percentage), expected)


class NonfiniteFinalMarksTests(unittest.TestCase):
    def test_nonfinite_values_return_finite_invalid_result(self):
        for position in range(3):
            for value in (float("nan"), float("inf"), float("-inf")):
                with self.subTest(position=position, value=value):
                    args = [40.0, 50.0, 50.0]
                    args[position] = value
                    result = GPAEngine.calculate_marks_needed_in_final(*args, "A")
                    self.assertFalse(result["is_achievable"])
                    self.assertIn("Invalid marks", result["status_message"])
                    for key in ("current_sessional", "sessional_total", "final_exam_total",
                                "marks_needed", "percentage_needed_in_final", "max_reachable_percentage"):
                        self.assertTrue(math.isfinite(result[key]), key)
                    self.assertEqual(result[("current_sessional", "sessional_total", "final_exam_total")[position]], 0.0)

    def test_valid_input_still_calculates(self):
        result = GPAEngine.calculate_marks_needed_in_final(40, 50, 50, "A")
        self.assertTrue(result["is_achievable"])
        self.assertEqual(result["marks_needed"], 45.0)
