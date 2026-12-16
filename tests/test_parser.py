"""Проверка синтаксиса и констант."""

import unittest
from decimal import Decimal

from src.parser import parse


class ParserTests(unittest.TestCase):
    def test_numbers(self):
        actual = parse("array(+2.0, -0.75, 0.000000000000000001)")
        self.assertEqual(actual, [2, Decimal("-0.75"), Decimal("1e-18")])

    def test_nested_comments_and_values(self):
        source = """# начало
        { _a2 = array(<!-- # }
        --> {B = array(1.0, # строка
        -2.0)}, array(3.0)), C = {D = {}} } # конец"""
        expected = {"_a2": [{"B": [1, -2]}, [3]], "C": {"D": {}}}
        self.assertEqual(parse(source), expected)

    def test_definitions(self):
        source = """(def A -2.0)
        (def B array([A], [A]))
        (def C {Data = [B]})
        array([C], {Copy = [C]})"""
        item = {"Data": [-2, -2]}
        self.assertEqual(parse(source), [item, {"Copy": item}])

    def test_root_reference(self):
        self.assertEqual(parse("(def _ array()) [_]"), [])

    def test_scope(self):
        parse("(def X 1.0) [X]")
        with self.assertRaisesRegex(ValueError, "Неизвестная"):
            parse("[X]")

    def test_invalid_inputs(self):
        cases = [
            "", "# только комментарий", "1", ".5", "1.", "1.0e2",
            "1.0 2.0", "1.0 <!--", "array(1.0,)", "array(1.0 2.0)",
            "array(,1.0)", "array({A=1.0)", "{lower=1.0}", "{1A=2.0}",
            "{A:1.0}", "{A=1.0,A=2.0}", "{A=1.0,}", "{A='text'}",
            "(def X 2.0)", "(def x 1.0) 2.0", "(def X [X]) [X]",
            "(def X 1.0)(def X 2.0)[X]", "(def X [Y])(def Y 1.0)[X]",
            "array({X=[Missing]})", "[A", "(def X 1.0) X",
        ]
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse(source)

    def test_location(self):
        with self.assertRaisesRegex(ValueError, "строка 2, столбец 5"):
            parse("{\nA = [Unknown]}")
