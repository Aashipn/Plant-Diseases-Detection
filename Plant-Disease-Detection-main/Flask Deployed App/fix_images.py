import pandas as pd
import requests
import os
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

def create_placeholder(text, filename):
    img = Image.new('RGB', (300, 300), color = (73, 109, 137))
    d = ImageDraw.Draw(img)
    # Just draw text roughly in the middle
    d.text((50, 150), text, fill=(255, 255, 0))
    img.save(filename)

def process_csv(csv_path, col_name, folder_name):
    df = pd.read_csv(csv_path, encoding='cp1252')
    os.makedirs(folder_name, exist_ok=True)
    
    new_urls = []
    for index, row in df.iterrows():
        url = row[col_name]
        filename = f"{index}.jpg"
        local_path = os.path.join(folder_name, filename)
        
        try:
            # Add User-Agent to avoid 403 Forbidden on some sites
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, timeout=5, headers=headers)
            if response.status_code == 200:
                img = Image.open(BytesIO(response.content))
                img = img.convert('RGB')
                img.save(local_path)
                new_urls.append(f"/{folder_name}/{filename}")
            else:
                create_placeholder("Image not found", local_path)
                new_urls.append(f"/{folder_name}/{filename}")
        except Exception as e:
            print(f"Failed to download {url}: {e}")
            create_placeholder("Image not found", local_path)
            new_urls.append(f"/{folder_name}/{filename}")
            
    df[col_name] = new_urls
    df.to_csv(csv_path, index=False, encoding='cp1252')
    print(f"Updated {csv_path}")

process_csv('disease_info.csv', 'image_url', 'static/disease_images')
process_csv('supplement_info.csv', 'supplement image', 'static/supplement_images')
