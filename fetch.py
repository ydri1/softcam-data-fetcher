import requests
import pandas as pd
from datetime import datetime

# Parse configs
config = {}
with open('config.ini', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            config[key.strip()] = value.strip()

if 'token' not in config:
    raise ValueError("Token not found in config.ini")
elif 'url' not in config:
    raise ValueError("URL not found in config.ini")

url = config.get('url')
if not url.endswith('?'):
    url += '?'

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}

params = {
    'keysoft': config.get('token'),
    'call': config.get('call', 'proposicoes'),
    'tipo': config.get('tipo', 'Indicacoes'),
    'pagina': 1
}

page_max = config.get('page_max', None)

def save_to_excel(data, filename=None):
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"indicacoes_{timestamp}.xlsx"
    
    if isinstance(data, list):
        df = pd.DataFrame(data)
    elif isinstance(data, dict):
        if 'data' in data:
            df = pd.DataFrame(data['data'])
        elif 'proposicoes' in data:
            df = pd.DataFrame(data['proposicoes'])
        else:
            df = pd.DataFrame([data])
    else:
        raise ValueError("Data format not supported")
    
    df.to_excel(filename, index=False)
    print(f"Data saved to {filename}")
    return filename


def fetch_pages():
    all_data = []
    page = 1
    
    while True:
        print(f"Fetching page {page}...")
        params['pagina'] = page                
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            
            page_data = None
            if isinstance(data, list):
                page_data = data
            elif isinstance(data, dict):
                if 'data' in data:
                    page_data = data['data']
                elif 'proposicoes' in data:
                    page_data = data['proposicoes']
                else:
                    page_data = [data]
            
            if not page_data or len(page_data) == 0:
                print(f"No more data found at page {page}. Stopping.")
                break
            elif page_max and page > int(page_max):
                print(f"Reached page_max limit of {page_max}. Stopping.")
                break
            all_data.extend(page_data)
            print(f"Found {len(page_data)} items on page {page}")
            page += 1
        else:
            print(f"Error on page {page}: {response.status_code} - {response.text}")
            break
    
    return all_data


print("Starting to fetch pages...")
fetch_data = fetch_pages()
if fetch_data:
    print(f"Total items fetched: {len(fetch_data)}")
    save_to_excel(fetch_data, config.get('output_file', None))
else:
    print("No data was fetched.")
