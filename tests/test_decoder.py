import unittest
from src.steg.decoder import Decoder

class TestDecoder(unittest.TestCase):

    def setUp(self):
        self.decoder = Decoder()

    def test_decode_image(self):
        # Test decoding a valid stego image
        result = self.decoder.decode_image('path/to/stego_image.png')
        self.assertIsNotNone(result)
        self.assertEqual(result, 'Expected message')

    def test_extract_message(self):
        # Test extracting a message from a valid stego image
        message = self.decoder.extract_message('path/to/stego_image.png')
        self.assertEqual(message, 'Expected message')

    def test_decode_invalid_image(self):
        # Test decoding an invalid image
        with self.assertRaises(ValueError):
            self.decoder.decode_image('path/to/invalid_image.png')

    def test_extract_message_from_non_stego_image(self):
        # Test extracting a message from a non-stego image
        message = self.decoder.extract_message('path/to/regular_image.png')
        self.assertIsNone(message)

if __name__ == '__main__':
    unittest.main()