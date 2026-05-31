import requests
import time
import os
import statistics

class MailCloudWebDAV:
    def __init__(self, login, password):
        self.login = login
        self.password = password
        self.base_url = "https://webdav.cloud.mail.ru/"
    
    def upload_file(self, file_path, remote_path):
        url = self.base_url + remote_path
        
        start = time.time()
        with open(file_path, "rb") as f:
            response = requests.put(url, data=f, auth=(self.login, self.password))
        end = time.time()
        
        if response.status_code not in [200, 201, 204]:
            raise Exception(f"Ошибка загрузки: {response.status_code} {response.text}")
        
        return end - start
    
    def download_file(self, remote_path, local_path):
        url = self.base_url + remote_path
        
        start = time.time()
        response = requests.get(url, auth=(self.login, self.password))
        end = time.time()
        
        if response.status_code != 200:
            raise Exception(f"Ошибка скачивания: {response.status_code}")
        
        with open(local_path, "wb") as f:
            f.write(response.content)
        
        return end - start


def create_test_file(file_path, size_mb):
    with open(file_path, "wb") as f:
        f.write(os.urandom(size_mb * 1024 * 1024))
    print(f"  Создан файл: {file_path} ({size_mb} МБ)")


def run_test(tester, service_name, file_sizes, repeat_count=3):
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
        if avg_upload > 0:
            print(f"    Скорость загрузки: {size_mb/avg_upload:.2f} Мбайт/с")
        if avg_download > 0:
            print(f"    Скорость скачивания: {size_mb/avg_download:.2f} Мбайт/с")
        
        results.append({
            "size_mb": size_mb,
            "upload_time": round(avg_upload, 3) if avg_upload > 0 else None,
            "download_time": round(avg_download, 3) if avg_download > 0 else None,
            "upload_speed": round(size_mb/avg_upload, 2) if avg_upload > 0 else None,
            "download_speed": round(size_mb/avg_download, 2) if avg_download > 0 else None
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
        upload_time = r['upload_time'] if r['upload_time'] else 'ошибка'
        download_time = r['download_time'] if r['download_time'] else 'ошибка'
        upload_speed = r['upload_speed'] if r['upload_speed'] else 'ошибка'
        download_speed = r['download_speed'] if r['download_speed'] else 'ошибка'
        print(f"{r['size_mb']:<12} {upload_time:<12} {download_time:<14} {upload_speed:<18} {download_speed}")


if __name__ == "__main__":
    MAIL_LOGIN = "ramazonovrn@mail.ru"  #ПОЧТА
    MAIL_PASSWORD = "ZflE3HTu8xCP1tiPXNg0"  #ПАРОЛЬ
    
    file_sizes = [1, 10, 50, 100]  
    repeat_count = 3  
    
    if MAIL_LOGIN != "ваша_почта@mail.ru" and MAIL_PASSWORD != "ваш_пароль":
        tester = MailCloudWebDAV(MAIL_LOGIN, MAIL_PASSWORD)
        results = run_test(tester, "Облако Mail.ru (WebDAV)", file_sizes, repeat_count)
        print_results_table(results, "Облако Mail.ru (WebDAV)")
    else:
        print("Вставьте логин и пароль от Mail.ru в переменные MAIL_LOGIN и MAIL_PASSWORD")
