import os
import shutil
import requests
from concurrent.futures import ThreadPoolExecutor

START = "2015-02"
END = "2025-12"
OUT = "/content/drive/MyDrive/oil-volatility-project/data/raw/gdelt"
TMP = "gdelt_tmp"
MASTER_LIST = "https://data.gdeltproject.org/gdeltv2/masterfilelist.txt"

def download(url, folder):
    path = os.path.join(folder, url.split("/")[-1])
    if os.path.exists(path):
        return True

    for _ in range(3):
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 404:  
                return True
            if r.status_code == 200:
                with open(path, "wb") as f:
                    f.write(r.content)
                return True
        except Exception:
            pass
    return False

def main():
    os.makedirs(OUT, exist_ok=True)
    print("getting file list...")
    lines = requests.get(MASTER_LIST).text.splitlines()

    months = {}
    for line in lines:
        if not line.strip().endswith(".export.CSV.zip"):
            continue
        url = line.split()[-1].replace("http://", "https://")
        name = url.split("/")[-1]
        month = name[:4] + "-" + name[4:6]
        if START <= month <= END:
            if month not in months:
                months[month] = []
            months[month].append(url)

    for month in sorted(months):
        tar_path = os.path.join(OUT, f"export_{month}.tar")
        if os.path.exists(tar_path):
            print(month, "already done")
            continue

        folder = os.path.join(TMP, month)
        os.makedirs(folder, exist_ok=True)
        with ThreadPoolExecutor(32) as pool:
            results = list(pool.map(lambda url: download(url, folder), months[month]))
        failed = results.count(False)
        
        if failed:
            print(month, failed, "files failed, run again to retry")
            continue

        n_files = len(os.listdir(folder))
        shutil.make_archive(os.path.join(OUT, "unfinished"), "tar", folder)
        os.rename(os.path.join(OUT, "unfinished.tar"), tar_path)
        shutil.rmtree(folder)
        print(month, "done,", n_files, "files")

if __name__ == "__main__":
    main()
