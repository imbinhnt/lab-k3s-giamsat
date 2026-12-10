import unittest

from app import xep_loai


class TestXepLoai(unittest.TestCase):
    def test_bien(self):
        self.assertEqual(xep_loai(8.5), "Giỏi")
        self.assertEqual(xep_loai(7.0), "Khá")
        self.assertEqual(xep_loai(5.0), "Trung bình")
        self.assertEqual(xep_loai(4.9), "Yếu")


if __name__ == "__main__":
    unittest.main()
