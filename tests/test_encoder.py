import unittest
from src.steg.encoder import Encoder

class TestEncoder(unittest.TestCase):

    def setUp(self):
        self.encoder = Encoder()

    def test_encode_image(self):
        # Test encoding an image with a message
        image_path = 'path/to/test_image.png'
        message = 'Hidden message'
        output_path = 'path/to/output_image.png'
        
        result = self.encoder.encode_image(image_path, message, output_path)
        self.assertTrue(result)
        # Additional checks can be added to verify the output image

    def test_embed_message(self):
        # Test embedding a message into an image
        image_path = 'path/to/test_image.png'
        message = 'Another hidden message'
        
        result_image = self.encoder.embed_message(image_path, message)
        self.assertIsNotNone(result_image)
        # Additional checks can be added to verify the embedded message

if __name__ == '__main__':
    unittest.main()