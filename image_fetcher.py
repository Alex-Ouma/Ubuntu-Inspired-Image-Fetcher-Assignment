import requests
import os
from urllib.parse import urlparse
import hashlib
from datetime import datetime

def get_file_hash(filepath):
    """Calculate SHA-256 hash of a file to check for duplicates."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def is_valid_image_content_type(content_type):
    """Check if the content type is a valid image type."""
    valid_types = ['image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/webp']
    return content_type.lower() in valid_types

def generate_unique_filename(base_filename, directory):
    """Generate a unique filename by appending timestamp if needed."""
    name, ext = os.path.splitext(base_filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_filename = base_filename
    counter = 1
    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{name}_{timestamp}_{counter}{ext}"
        counter += 1
    return new_filename

def fetch_and_save_image(url, directory="Fetched_Images"):
    """Fetch and save an image from a URL with safety checks."""
    try:

        headers = {
            'User-Agent': 'UbuntuImageFetcher/1.0 (Educational Purpose; Contact: student@example.com)'
        }

        response = requests.get(url, headers=headers, timeout=10, stream=True)
        response.raise_for_status() 
        
        content_type = response.headers.get('content-type', '')
        if not is_valid_image_content_type(content_type):
            return False, f"Invalid content type: {content_type}"
        
        content_length = int(response.headers.get('content-length', 0))
        if content_length > 10 * 1024 * 1024:
            return False, "Image size exceeds 10MB limit"
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename or not os.path.splitext(filename)[1]:
            filename = "downloaded_image.jpg"

        filename = generate_unique_filename(filename, directory)
        filepath = os.path.join(directory, filename)
        
        temp_filepath = filepath + '.tmp'
        with open(temp_filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_hash = get_file_hash(temp_filepath)
        existing_hashes = set()
        for existing_file in os.listdir(directory):
            if existing_file.endswith('.tmp'):
                continue
            existing_path = os.path.join(directory, existing_file)
            if os.path.isfile(existing_path) and get_file_hash(existing_path) == file_hash:
                os.remove(temp_filepath)
                return False, f"Duplicate image found: {existing_file}"

        os.rename(temp_filepath, filepath)
        return True, f"Successfully fetched and saved: {filepath}"
    
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {e}"
    except Exception as e:
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)
        return False, f"An error occurred: {e}"

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    os.makedirs("Fetched_Images", exist_ok=True)
    
    print("Enter image URLs (comma-separated or press Enter twice to finish):")
    urls = []
    while True:
        user_input = input("URL (or Enter to finish): ")
        if not user_input:
            break
        urls.extend([url.strip() for url in user_input.split(',') if url.strip()])
    
    if not urls:
        print("✗ No URLs provided.")
        return

    for url in urls:
        print(f"\nProcessing: {url}")
        success, message = fetch_and_save_image(url)
        if success:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")
    
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()