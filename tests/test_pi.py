import unittest
import numpy as np

from src.serial.pi_serial import estimate_pi_serial


class TestPiEstimation(unittest.TestCase):

    def test_pi_is_between_3_and_4(self):
        result = estimate_pi_serial(100_000)
        self.assertGreater(result, 3.0)
        self.assertLess(result, 4.0)

    def test_pi_accuracy(self):
        result = estimate_pi_serial(1_000_000)
        self.assertAlmostEqual(result, np.pi, delta=0.01)

    def test_same_seed_gives_same_result(self):
        first = estimate_pi_serial(100_000, seed=42)
        second = estimate_pi_serial(100_000, seed=42)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
