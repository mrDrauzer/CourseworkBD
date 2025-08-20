import requests
import os

FILENAME = "employers_ids.txt"

def load_existing_ids(filename=FILENAME) -> dict:
    """Загрузить существующие ID из файла в словарь {название: id}"""
    employers = {}
    if not os.path.exists(filename):
        return employers
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                name, eid = line.strip().split("||")
                employers[name] = eid
    return employers

def save_id(name: str, eid: str, filename=FILENAME) -> None:
    """Сохранить новую пару название - ID в файл"""
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"{name}||{eid}\n")

def search_employer_id_by_name(name: str) -> dict:
    """Ищет ID работодателей по названию через API вакансий"""
    url = "https://api.hh.ru/vacancies"
    params = {"text": name, "per_page": 5}
    response = requests.get(url, params=params)
    response.raise_for_status()
    vacancies = response.json().get("items", [])
    found = {}
    for vac in vacancies:
        employer = vac.get("employer")
        if employer:
            ename = employer.get("name")
            eid = employer.get("id")
            if ename and eid:
                found[ename] = eid
    return found

def main():
    employers = load_existing_ids()

    while True:
        query = input("Введите название работодателя для поиска (или 'exit' для выхода): ").strip()
        if query.lower() == "exit":
            print("Выход.")
            break
        if query in employers:
            print(f"Работодатель '{query}' уже есть в файле с ID: {employers[query]}")
            continue

        found_employers = search_employer_id_by_name(query)
        if not found_employers:
            print("Не найдено работодателей по запросу.")
            continue

        print("Найденные работодатели и их ID:")
        for i, (ename, eid) in enumerate(found_employers.items(), 1):
            print(f"{i}. {ename} (ID: {eid})")

        choice = input(f"Введите номер работодателя для сохранения (1-{len(found_employers)}), или '0' чтобы пропустить: ").strip()
        if choice.isdigit():
            choice_num = int(choice)
            if 1 <= choice_num <= len(found_employers):
                selected_name = list(found_employers.keys())[choice_num - 1]
                selected_id = found_employers[selected_name]
                save_id(selected_name, selected_id)
                employers[selected_name] = selected_id
                print(f"Работодатель '{selected_name}' с ID {selected_id} сохранён.")
            else:
                print("Операция пропущена.")
        else:
            print("Некорректный ввод, операция пропущена.")

import os

def read_employer_ids(filename: str = None) -> list:
    """Читает ID работодателей из файла и возвращает список ID."""
    if filename is None:
        # Путь к файлу по умолчанию - файл рядом с этим скриптом
        base_dir = os.path.dirname(os.path.abspath(__file__))
        filename = os.path.join(base_dir, "employers_ids.txt")
    else:
        # Если передан относительный путь, делаем его относительным к корню проекта
        if not os.path.isabs(filename):
            # base_dir теперь - корень проекта, на папку выше src/
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filename = os.path.join(base_dir, filename)

    employer_ids = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                parts = line.split("||")
                if len(parts) == 2:
                    employer_ids.append(parts[1])
    return employer_ids



if __name__ == "__main__":
    main()