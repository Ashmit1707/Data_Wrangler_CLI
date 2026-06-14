import os
import requests

DEFAULT_TITANIC_URL = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"

def download_csv(url: str, output_path: str) -> None:
    """
    Downloads a CSV file from a given URL and saves it to the output path.
    If URL is not provided, defaults to the Titanic dataset URL.
    """
    if not url:
        url = DEFAULT_TITANIC_URL
    
    print(f"Initiating download from: {url}")
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # Ensure parent directories exist
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            
        total_bytes = int(response.headers.get('content-length', 0))
        bytes_downloaded = 0
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=1024 * 64):
                if chunk:
                    f.write(chunk)
                    bytes_downloaded += len(chunk)
                    if total_bytes > 0:
                        percent = (bytes_downloaded / total_bytes) * 100
                        print(f"Progress: {percent:.1f}% ({bytes_downloaded}/{total_bytes} bytes)", end='\r')
                    else:
                        print(f"Downloaded: {bytes_downloaded} bytes", end='\r')
        
        print(f"\nSuccess! Saved to {os.path.abspath(output_path)}")
    except requests.exceptions.RequestException as e:
        print(f"\nNetwork error during download: {e}")
        raise
    except IOError as e:
        print(f"\nFile I/O error writing to {output_path}: {e}")
        raise
