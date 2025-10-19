#!/usr/bin/env python3

import cgi
import os
from src.steg.encoder import Encoder
from src.steg.decoder import Decoder

def main():
    print("Content-Type: text/html")    
    print()  # End of headers

    form = cgi.FieldStorage()
    action = form.getvalue('action')

    if action == 'encode':
        fileitem = form['file']
        message = form.getvalue('message')

        if fileitem.filename:
            filepath = os.path.join('/tmp', os.path.basename(fileitem.filename))
            with open(filepath, 'wb') as f:
                f.write(fileitem.file.read())

            encoder = Encoder()
            stego_image_path = encoder.encode_image(filepath, message)

            print(f"<h1>Encoding Successful</h1>")
            print(f"<p>Stego image created at: {stego_image_path}</p>")
        else:
            print("<h1>Error: No file uploaded</h1>")

    elif action == 'decode':
        fileitem = form['file']

        if fileitem.filename:
            filepath = os.path.join('/tmp', os.path.basename(fileitem.filename))
            with open(filepath, 'wb') as f:
                f.write(fileitem.file.read())

            decoder = Decoder()
            extracted_message = decoder.extract_message(filepath)

            print(f"<h1>Decoding Successful</h1>")
            print(f"<p>Extracted message: {extracted_message}</p>")
        else:
            print("<h1>Error: No file uploaded</h1>")

    else:
        print("<h1>Error: Invalid action</h1>")

if __name__ == "__main__":
    main()