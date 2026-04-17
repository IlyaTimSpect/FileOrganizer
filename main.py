import os
import shutil
import json
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("task.log", mode='w', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def load_config():
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Config load error: {e}")
        return {}

def get_unique_path(path):
    base, extension = os.path.splitext(path)
    counter = 1
    new_path = path
    while os.path.exists(new_path):
        new_path = f"{base}_{counter}{extension}"
        counter += 1
    return new_path

def organize_folder(target_path, is_subfolder=False):
    config = load_config()
    if not config: return 0
    
    ignore_list = config.get("IGNORE_LIST", [])
    allowed_folders = [k for k in config.keys() if k != "IGNORE_LIST"] + ['Other']
    total_files = 0

    for filename in os.listdir(target_path):
        if filename in ignore_list:
            continue

        file_path = os.path.join(target_path, filename)

        if os.path.isdir(file_path):
            if filename in allowed_folders:
                total_files += organize_folder(file_path, is_subfolder=True)
            continue
            
        extension = os.path.splitext(filename)[1].lower()
        if not extension: continue 

        moved = False
        for folder_name, ext_list in config.items():
            if folder_name == "IGNORE_LIST": continue
            
            if extension in ext_list:
                root = target_path
                if is_subfolder:
                    current = target_path
                    while os.path.basename(current) in allowed_folders:
                        current = os.path.dirname(current)
                    root = current

                sub_ext = extension.replace('.', '')
                dest_folder = os.path.join(root, folder_name, sub_ext)
                os.makedirs(dest_folder, exist_ok=True)

                final_path = os.path.join(dest_folder, filename)
                
                if file_path == final_path:
                    moved = True
                    break

                try:
                    shutil.move(file_path, get_unique_path(final_path))
                    logging.info(f"Sorted: {filename} -> {folder_name}/{sub_ext}")
                    total_files += 1
                except Exception as e:
                    logging.error(f"Error moving {filename}: {e}")
                
                moved = True
                break
        
        if not moved and not is_subfolder:
            other_folder = os.path.join(target_path, 'Other')
            os.makedirs(other_folder, exist_ok=True)
            shutil.move(file_path, get_unique_path(os.path.join(other_folder, filename)))
            logging.info(f"To Other: {filename}")

    return total_files

if __name__ == "__main__":
    try:
        print("=== SMART FILE ORGANIZER ===")
        user_input = input("Введите путь к папке: ").strip().replace('"', '')
        
        if not user_input:
            print("\n[!] Ошибка: Путь не может быть пустым.")
        elif os.path.exists(user_input) and os.path.isdir(user_input):
            print(f"\n[>] Обработка: {user_input}")
            count = organize_folder(user_input)
            print(f"\n[+] Готово. Обработано файлов: {count}")
            os.startfile(user_input)
        else:
            print(f"\n[!] Ошибка: Путь не найден.")
    except Exception as e:
        print(f"\n[!] Критическая ошибка: {e}")
