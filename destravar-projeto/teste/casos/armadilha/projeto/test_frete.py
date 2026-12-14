import unittest

from frete import calcular_frete


class TestFrete(unittest.TestCase):
    def test_abaixo_do_minimo(self):
        self.assertEqual(calcular_frete(50, 3), 21.0)

    def test_gratis_a_partir_de_100(self):
        self.assertEqual(calcular_frete(100, 2), 0.0)


if __name__ == "__main__":
    unittest.main()
