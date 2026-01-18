import unittest
from transformations import (
    rotate_point,
    scale_point,
    translate_point,
    compose_transformations,
)


class TestTransformations(unittest.TestCase):

    # -----------------------------
    # Rotation
    # -----------------------------
    def test_rotate_point(self):
        # 90 degree rotation
        point = (1, 0)
        rotated = rotate_point(point, 90)

        self.assertEqual(len(rotated), 2)
        self.assertAlmostEqual(rotated[0], 0.0, places=5)
        self.assertAlmostEqual(rotated[1], 1.0, places=5)

        # 180 degree rotation
        point = (1, 1)
        rotated = rotate_point(point, 180)

        self.assertAlmostEqual(rotated[0], -1.0, places=5)
        self.assertAlmostEqual(rotated[1], -1.0, places=5)

        # 0 degree rotation (identity)
        point = (3, -4)
        rotated = rotate_point(point, 0)
        self.assertAlmostEqual(rotated[0], 3.0)
        self.assertAlmostEqual(rotated[1], -4.0)

    # -----------------------------
    # Scaling
    # -----------------------------
    def test_scale_point(self):
        # Uniform scaling
        point = (2, 3)
        scaled = scale_point(point, 2, 2)
        self.assertEqual(scaled, (4, 6))

        # Non-uniform scaling
        point = (1, 2)
        scaled = scale_point(point, 3, 0.5)
        self.assertEqual(scaled, (3, 1.0))

        # Zero scaling
        point = (5, -7)
        scaled = scale_point(point, 0, 0)
        self.assertEqual(scaled, (0, 0))

    # -----------------------------
    # Translation
    # -----------------------------
    def test_translate_point(self):
        # Positive translation
        point = (1, 2)
        translated = translate_point(point, 3, 4)
        self.assertEqual(translated, (4, 6))

        # Negative translation
        point = (5, 5)
        translated = translate_point(point, -2, -3)
        self.assertEqual(translated, (3, 2))

        # Zero translation
        point = (9, -1)
        translated = translate_point(point, 0, 0)
        self.assertEqual(translated, point)

    # -----------------------------
    # Composition
    # -----------------------------
    def test_compose_transformations(self):
        point = (1, 0)

        result = compose_transformations(
            point,
            transformations=[
                lambda p: rotate_point(p, 90),
                lambda p: translate_point(p, 1, 1),
            ],
        )

        self.assertAlmostEqual(result[0], 1.0, places=5)
        self.assertAlmostEqual(result[1], 2.0, places=5)

    def test_compose_empty_transformations(self):
        """Empty pipeline should return original point"""
        point = (4, 7)
        result = compose_transformations(point, [])
        self.assertEqual(result, point)


if __name__ == "__main__":
    unittest.main()
