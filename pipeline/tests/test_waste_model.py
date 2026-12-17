"""Tests for the AI model. Small invented pictures only, and no real training."""
import pathlib
import sys
import types
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import waste_model as wm

BARE = [0.08, 0.10, 0.13, 0.18, 0.25, 0.22]   # NDVI about 0.16
GREEN = [0.03, 0.06, 0.04, 0.40, 0.18, 0.09]  # NDVI about 0.82


def picture(values, size=80):
    return np.repeat(np.repeat(np.array(values, "float32")[:, None, None], size, 1), size, 2)


def grid_with_site():
    site = np.zeros((80, 80), bool)
    site[30:50, 30:50] = True
    return types.SimpleNamespace(site=site)


class FeatureTest(unittest.TestCase):
    def test_one_named_number_per_feature_and_never_nan(self):
        img = picture(BARE)
        img[:, 5, 5] = np.nan
        f = wm.features(img)
        self.assertEqual(f.shape, (80, 80, len(wm.NAMES)))
        self.assertTrue(np.isfinite(f).all())

    def test_plant_index_of_a_known_pixel(self):
        self.assertAlmostEqual(float(wm.features(picture(GREEN))[9, 9, wm.NAMES.index("ndvi")]), 0.36 / 0.44, places=2)


class LabelTest(unittest.TestCase):
    def test_green_pixels_are_left_out_on_both_sides(self):
        img = picture(BARE)
        img[:, :, :40] = np.array(GREEN, "float32")[:, None, None]
        dump, other = wm.label_masks(grid_with_site(), img)
        self.assertTrue(dump.any() and other.any())
        self.assertFalse(dump[:, :40].any() or other[:, :40].any())

    def test_no_pixel_within_100_m_of_the_outline_counts_as_other_land(self):
        _, other = wm.label_masks(grid_with_site(), picture(BARE))
        self.assertFalse(other[30:50, 20:60].any())
        self.assertTrue(other[40, 10])

    def test_pixels_without_a_clear_view_are_left_out(self):
        img = picture(BARE)
        img[:, 40, 40] = np.nan
        self.assertFalse(wm.label_masks(grid_with_site(), img)[0][40, 40])


class LeaveOneOutTest(unittest.TestCase):
    def test_a_site_is_never_scored_by_a_model_that_saw_it(self):
        data = {slug: (np.full((4, 1), n, "float32"), np.array([0, 1, 0, 1])) for n, slug in enumerate("abc")}
        seen = []

        def fit(X, y):
            seen.append(set(X[:, 0]))
            return types.SimpleNamespace(predict=lambda T: T[:, 0])

        models = wm.leave_one_out(data, fit)
        self.assertEqual(list(models), ["a", "b", "c"])
        self.assertEqual(seen, [{1, 2}, {0, 2}, {0, 1}])


class GateTest(unittest.TestCase):
    def test_both_limits(self):
        self.assertEqual(wm.gate(0.85, 0.80), "passed")
        self.assertEqual(wm.gate(0.849, 0.60), "failed")
        self.assertEqual(wm.gate(0.90, 0.86), "failed")


class CardTest(unittest.TestCase):
    def card(self):
        y = np.array([0] * 60 + [1] * 60)
        X = np.zeros((120, len(wm.NAMES)), "float32")
        few = np.array([0] * 115 + [1] * 5)
        data = {"town": (X, y), "tiny": (X, few), "ref": (X, y)}
        return wm.model_card(data, {"town": y * 0.8, "tiny": few * 0.8, "ref": y * 0.8}, ["town", "tiny"])

    def test_fields_are_the_ones_in_the_contract(self):
        self.assertEqual(set(self.card()), {
            "schema_version", "is_sample", "model", "validation", "sites", "pixels", "auc_unseen_sites",
            "auc_bare_soil_index", "precision", "recall", "gate", "per_site", "known_limits"})
        self.assertIs(self.card()["is_sample"], False)

    def test_perfect_scores_give_an_auc_of_one_over_all_sites(self):
        card = self.card()
        self.assertEqual((card["auc_unseen_sites"], card["sites"], card["pixels"], card["gate"]), (1, 3, 360, "passed"))

    def test_reference_sites_are_counted_but_not_listed(self):
        self.assertEqual([s["slug"] for s in self.card()["per_site"]], ["tiny", "town"])

    def test_a_site_with_almost_no_bare_dump_pixels_gets_no_auc_of_its_own(self):
        rows = {s["slug"]: s for s in self.card()["per_site"]}
        self.assertIsNone(rows["tiny"]["auc"])
        self.assertIsNone(rows["tiny"]["recall"])
        self.assertEqual(rows["town"], {"slug": "town", "auc": 1, "recall": 1, "false_alarm": 0})


class MapTest(unittest.TestCase):
    def test_green_land_is_never_waste_and_hidden_pixels_stay_unknown(self):
        img = picture(BARE)
        img[:, :, :20] = np.array(GREEN, "float32")[:, None, None]
        img[:, 40, 40] = np.nan
        sure = types.SimpleNamespace(predict=lambda X: np.ones(len(X)))
        p = wm.waste_map(sure, img)
        self.assertEqual((p[5, 5], p[5, 70]), (0, 1))
        self.assertTrue(np.isnan(p[40, 40]))


if __name__ == "__main__":
    unittest.main()
