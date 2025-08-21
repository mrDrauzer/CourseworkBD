from src.api_hh import HHApi
from src.db_create import create_db, create_tables
from src.db_manager import DBManager
from src.id_search import read_employer_ids

EMPLOYERS = read_employer_ids("src/employers_ids.txt")  # Загрузка ID компаний из файла

def format_salary(sal_from, sal_to):
    """
    Форматирует зарплату для вывода пользователю.

    :param sal_from: Нижняя граница зарплаты (int или None)
    :param sal_to: Верхняя граница зарплаты (int или None)
    :return: Отформатированная строка с описанием зарплаты
    """
    if sal_from is None and sal_to is None:
        return "Не указана"
    elif sal_from is not None and sal_to is not None:
        return f"От {sal_from} до {sal_to} руб."
    elif sal_from is not None:
        return f"От {sal_from} руб."
    else:  # sal_to is not None
        return f"До {sal_to} руб."

def main():
    """
    Основная функция запуска проекта.
    Создает базу данных и таблицы, загружает данные о работодателях и вакансиях,
    сохраняет их в базу, а затем выводит статистику и результаты поиска.
    """
    # Создание базы данных и таблиц
    create_db()
    create_tables()

    hh = HHApi(EMPLOYERS)
    db = DBManager()

    # Загрузка данных о работодателях и их вакансиях в БД
    for emp_id in EMPLOYERS:
        employer = hh.get_employer(emp_id)
        db.insert_employer(employer)

        vacancies = hh.get_vacancies(emp_id)
        for vac in vacancies:
            db.insert_vacancy(vac, emp_id)

    db.conn.commit()  # Фиксируем изменения в базе

    # Получение и вывод отчетов
    print("Компании и количество вакансий:")
    for company, count in db.get_companies_and_vacancies_count():
        print(f"{company}: {count} вакансий")

    avg_salary = db.get_avg_salary()
    print(f"\nСредняя зарплата по вакансиям: {avg_salary:.2f}")

    print("\nВакансии с зарплатой выше средней:")
    for company, title, sal_from, sal_to, url in db.get_vacancies_with_higher_salary():
        salary_str = format_salary(sal_from, sal_to)
        print(f"{company} - {title} | {salary_str} | {url}")

    keyword = "python"
    print(f"\nВакансии, содержащие ключевое слово '{keyword}':")
    for company, title, sal_from, sal_to, url in db.get_vacancies_with_keyword(keyword):
        salary_str = format_salary(sal_from, sal_to)
        print(f"{company} - {title} | {salary_str} | {url}")

    db.close()

if __name__ == "__main__":
    main()
