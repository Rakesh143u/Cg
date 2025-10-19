# cgi-steganography/README.md

# CGI Steganography Application

This project is a CGI-based steganography application that allows users to hide messages within images and extract them later. The application provides a user-friendly web interface for encoding and decoding messages, along with a command-line interface for advanced users.

## Features

- **Image Encoding**: Embed a secret message into an image file.
- **Image Decoding**: Extract the hidden message from a stego image.
- **Web Interface**: A simple and intuitive web interface for users to upload images and messages.
- **Command-Line Interface**: Interact with the application via terminal commands for advanced usage.
- **Unit Testing**: Comprehensive tests for the encoding and decoding functionalities.

## Project Structure

```
cgi-steganography
├── src
│   ├── steg
│   │   ├── __init__.py
│   │   ├── core.py
│   │   ├── encoder.py
│   │   ├── decoder.py
│   │   └── utils.py
│   └── cli.py
├── cgi-bin
│   └── stego.cgi
├── web
│   ├── templates
│   │   ├── index.html
│   │   ├── upload.html
│   │   └── result.html
│   └── static
│       ├── css
│       │   └── styles.css
│       └── js
│           └── app.js
├── tests
│   ├── test_encoder.py
│   └── test_decoder.py
├── requirements.txt
├── pyproject.toml
├── .env.example
└── README.md
```

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/cgi-steganography.git
   cd cgi-steganography
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Set up environment variables by copying `.env.example` to `.env` and modifying it as needed.

## Usage

### Web Interface

1. Start a web server (e.g., using Python's built-in HTTP server):
   ```
   python -m http.server
   ```

2. Navigate to `http://localhost:8000/web/templates/index.html` in your web browser.

3. Follow the instructions to upload an image and a message for encoding or decoding.

### Command-Line Interface

Run the CLI with the following command:
```
python src/cli.py --help
```
This will display the available commands and options for encoding and decoding messages.

## Testing

To run the unit tests, use the following command:
```
pytest tests/
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.