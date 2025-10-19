# CLI for Steganography Application

import argparse
from steg.encoder import Encoder
from steg.decoder import Decoder

def main():
    parser = argparse.ArgumentParser(description="Steganography CLI Tool")
    subparsers = parser.add_subparsers(dest='command')

    # Subparser for encoding
    encode_parser = subparsers.add_parser('encode', help='Embed a message into an image')
    encode_parser.add_argument('image', type=str, help='Path to the image file')
    encode_parser.add_argument('message', type=str, help='Message to embed')

    # Subparser for decoding
    decode_parser = subparsers.add_parser('decode', help='Extract a message from a stego image')
    decode_parser.add_argument('image', type=str, help='Path to the stego image')

    args = parser.parse_args()

    if args.command == 'encode':
        encoder = Encoder()
        encoder.encode_image(args.image, args.message)
        print(f"Message embedded into {args.image} successfully.")
    
    elif args.command == 'decode':
        decoder = Decoder()
        message = decoder.decode_image(args.image)
        print(f"Extracted message: {message}")

if __name__ == "__main__":
    main()