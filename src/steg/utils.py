def validate_image_format(file_path):
    valid_formats = ['.png', '.jpg', '.jpeg', '.bmp']
    if not any(file_path.endswith(ext) for ext in valid_formats):
        raise ValueError("Invalid image format. Supported formats are: PNG, JPG, JPEG, BMP.")

def read_image(file_path):
    validate_image_format(file_path)
    with open(file_path, 'rb') as image_file:
        return image_file.read()

def write_image(file_path, data):
    with open(file_path, 'wb') as image_file:
        image_file.write(data)

def is_file_empty(file_path):
    return os.path.getsize(file_path) == 0

def get_file_extension(file_path):
    return os.path.splitext(file_path)[1]