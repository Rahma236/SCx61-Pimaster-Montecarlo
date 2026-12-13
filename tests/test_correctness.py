
import unittest
import numpy as np

from mpi4py import MPI
from src.distributed.mpi_dynamic.pi_dynamic import estimate_pi_dynamic


class TestDistributedPi(unittest.TestCase):

    def test_dynamic_pi_is_between_3_and_4(self):
        result = estimate_pi_dynamic(1_000_000, chunk_size=100_000)

        if MPI.COMM_WORLD.Get_rank() == 0:
            self.assertGreater(result, 3.0)
            self.assertLess(result, 4.0)

    def test_dynamic_pi_accuracy(self):
        result = estimate_pi_dynamic(1_000_000, chunk_size=100_000)

        if MPI.COMM_WORLD.Get_rank() == 0:
            self.assertAlmostEqual(result, np.pi, delta=0.02)


if __name__ == "__main__":
    unittest.main()
