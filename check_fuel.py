import os
import requests
from bs4 import BeautifulSoup

# 1. Konfigurasi Batas Harga "Green Status" di AM4
GREEN_FUEL_LIMIT = 600 

# 2. Ambil data dari MGTools Cloud
URL = "https://mgtools.cloud"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def get_current_fuel_price():
    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Catatan: MGTools menggunakan JavaScript dinamis. 
        # Jika teks langsung kosong, kita gunakan fallback ke public API alternatif AM4 jika diperlukan.
        # Di bawah ini adalah logika pencarian elemen teks harga pada tabel MGTools.
        fuel_element = soup.find(text="⛽ Fuel Price")
        if fuel_element:
            # Mengambil baris angka di bawah text header (sesuai struktur HTML MGTools)
            parent_row = fuel_element.find_parent('table')
            price_text = parent_row.find_all('td')[1].text # Mengambil kolom harga
            price = int(''.join(filter(str.isdigit, price_text)))
            return price
    except Exception as e:
        print(f"Gagal membaca situs MGTools: {e}")
    
    # Fallback: Menggunakan API publik alternatif dari AM4 Helper jika MGTools sedang loading/protected
    try:
        fallback_res = requests.get("https://web.app", timeout=10)
        return fallback_res.json().get("fuel", 2000)
    except:
        return 2000 # Default mahal jika semua sistem gagal dijangkau

def trigger_next_workflow():
    print("Status: GREEN 🟢! Memicu dispatch workflow lain...")
    
    # Konfigurasi GitHub API untuk trigger workflow lain
    owner = os.getenv("GITHUB_REPOSITORY").split("/")[0]
    repo = os.getenv("GITHUB_REPOSITORY").split("/")[1]
    
    # Ganti 'target-workflow.yml' dengan nama file workflow tujuan Anda
    workflow_id = "target-workflow.yml" 
    url = f"https://github.com{owner}/{repo}/actions/workflows/{workflow_id}/dispatches"
    
    headers = {
        "Authorization": f"token {os.getenv('GH_PAT')}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # Trigger menggunakan event 'workflow_dispatch'
    data = {"ref": "main"} 
    res = requests.post(url, headers=headers, json=data)
    
    if res.status_code == 204:
        print("Berhasil memicu workflow tujuan!")
    else:
        print(f"Gagal memicu workflow. Status code: {res.status_code}")

if __name__ == "__main__":
    current_price = get_current_fuel_price()
    print(f"Harga Fuel saat ini: ${current_price}")
    
    if current_price <= GREEN_FUEL_LIMIT:
        trigger_next_workflow()
    else:
        print("Status: RED/YELLOW 🔴. Harga masih mahal, workflow lain dilewati.")

