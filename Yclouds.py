import requests
import time
import os
import statistics

class YandexDiskTester:
    def __init__(self, token):
        self.token = token
        self.base_url = "https://cloud-api.yandex.net/v1/disk/"
        self.headers = {"Authorization": f"OAuth {self.token}"}
    
    def upload_file(self, file_path, remote_path):
        url = self.base_url + "resources/upload"
        params = {"path": remote_path, "overwrite": "true"}
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code != 200:
            raise Exception(f"Ошибка получения ссылки: {response.text}")
        
        upload_url = response.json().get("href")
        
        start = time.time()
        with open(file_path, "rb") as f:
            upload_response = requests.put(upload_url, data=f)
        end = time.time()
        
        if upload_response.status_code not in [200, 201]:
            raise Exception(f"Ошибка загрузки: {upload_response.text}")
        
        return end - start
    
    def download_file(self, remote_path, local_path):
        
        url = self.base_url + "resources/download"
        params = {"path": remote_path}
        response = requests.get(url, headers=self.headers, params=params)
        
        if response.status_code != 200:
            raise Exception(f"Ошибка получения ссылки: {response.text}")
        
        download_url = response.json().get("href")
        
        start = time.time()
        download_response = requests.get(download_url)
        end = time.time()
        
        if download_response.status_code != 200:
            raise Exception(f"Ошибка скачивания: {download_response.text}")
        
        with open(local_path, "wb") as f:
            f.write(download_response.content)
        
        return end - start


def create_test_file(file_path, size_mb):
        with open(file_path, "wb") as f:
        f.write(os.urandom(size_mb * 1024 * 1024))
    print(f"  Создан файл: {file_path} ({size_mb} МБ)")


def run_test_for_service(tester, service_name, file_sizes, repeat_count=5):
        print(f"\n{'='*50}")
    print(f"Тестирование {service_name}")
    print(f"{'='*50}")
    
    results = []
    
    for size_mb in file_sizes:
        test_file = f"test_{size_mb}mb.dat"
        remote_file = f"test_{size_mb}mb.dat"
        downloaded_file = f"downloaded_{size_mb}mb.dat"
        
        print(f"\n--- Размер файла: {size_mb} МБ ---")
        
        create_test_file(test_file, size_mb)
        
        upload_times = []
        download_times = []
        
        for i in range(repeat_count):
            print(f"  Попытка {i+1}/{repeat_count}:", end=" ")
            
            # Upload
            try:
                upload_time = tester.upload_file(test_file, remote_file)
                upload_times.append(upload_time)
                print(f"upload={upload_time:.3f}c", end=", ")
            except Exception as e:
                print(f"Ошибка upload: {e}")
                continue
            
            # Download
            try:
                download_time = tester.download_file(remote_file, downloaded_file)
                download_times.append(download_time)
                print(f"download={download_time:.3f}c")
            except Exception as e:
                print(f"Ошибка download: {e}")
            
            time.sleep(1)          

        avg_upload = statistics.mean(upload_times) if upload_times else 0
        avg_download = statistics.mean(download_times) if download_times else 0
        
        print(f"\n  ИТОГО для {size_mb} МБ:")
        print(f"    Среднее время загрузки: {avg_upload:.3f} с")
        print(f"    Среднее время скачивания: {avg_download:.3f} с")
        print(f"    Скорость загрузки: {size_mb/avg_upload:.2f} Мбайт/с")
        print(f"    Скорость скачивания: {size_mb/avg_download:.2f} Мбайт/с")
        
        results.append({
            "size_mb": size_mb,
            "upload_time": round(avg_upload, 3),
            "download_time": round(avg_download, 3),
            "upload_speed": round(size_mb/avg_upload, 2),
            "download_speed": round(size_mb/avg_download, 2)
        })
        
        if os.path.exists(test_file):
            os.remove(test_file)
        if os.path.exists(downloaded_file):
            os.remove(downloaded_file)
    
    return results


def print_results_table(results, service_name):
    print(f"\n{'='*60}")
    print(f"Результаты: {service_name}")
    print(f"{'='*60}")
    print(f"{'Размер, МБ':<12} {'Upload, c':<12} {'Download, c':<14} {'Скорость upload':<18} {'Скорость download'}")
    print(f"{'-'*60}")
    for r in results:
        print(f"{r['size_mb']:<12} {r['upload_time']:<12} {r['download_time']:<14} {r['upload_speed']:<18} {r['download_speed']}")


if __name__ == "__main__":
    YANDEX_TOKEN = "y0__wgBEICB7fEFGNuWAyDEn_LbF5iCITG7vJrTKKI2XxVaCGGbY7Xr"
    
    file_sizes = [1, 10, 50, 100]  
    repeat_count = 3  
    
    tester = YandexDiskTester(YANDEX_TOKEN)
    results = run_test_for_service(tester, "Яндекс.Диск", file_sizes, repeat_count)
    print_results_table(results, "Яндекс.Диск")
