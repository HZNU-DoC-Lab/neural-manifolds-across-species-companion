"""Small software checks with artificial inputs. No experimental observations."""
import unittest
import numpy as np
from neural_manifolds import tasks, rescue, statistics


class Checks(unittest.TestCase):
    def test_alignment(self):
        x = np.random.default_rng(7).normal(size=(20, 3))
        y = x[:, [2, 0, 1]] + 2
        np.testing.assert_allclose(rescue.apply(x, rescue.affine(x,y,True)), y)

    def test_generation(self):
        for task in tasks.TASKS:
            batch = tasks.TaskGenerator(task, 1000, 'validation').sample(3)
            self.assertEqual(batch.observations.shape[0], 3)
            self.assertTrue(np.isfinite(batch.observations).all())

    def test_holm(self):
        np.testing.assert_allclose(statistics.holm_adjust(np.array([.1,.02,.5])), [.2,.06,.5])

    def test_recurrent_and_causal(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch is optional")
        from neural_manifolds.tcn import Causal, nm
        torch.manual_seed(7)
        a = torch.ones(2, 4)
        cut = rescue.ModularIntervention('exchange',1,[1,3])
        x, y = cut.messages(2,a,a,[],[])
        self.assertTrue(torch.equal(x,y) and torch.equal(x[1],a[1]) and not x[0].any())
        model = Causal()
        x = torch.randn(3, 16, len(nm.FEATURES))
        z = x.clone()
        z[:, 8:] += 1
        self.assertTrue(torch.equal(model(x)[0][:,:8], model(z)[0][:,:8]))


if __name__ == '__main__':
    unittest.main()
