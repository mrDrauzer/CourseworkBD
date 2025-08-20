import psycopg2
from typing import List, Tuple
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

class DBManager:
    """
    Класс для работы с базой данных PostgreSQL.
    Обеспечивает подключение и методы для работы с работодателями и вакансиями.
    """

    def __init__(self):
        """Инициализация подключения к базе данных и курсора."""
        self.conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        self.cur = self.conn.cursor()

    def insert_employer(self, employer: dict) -> None:
        """
        Вставляет работодателя в таблицу employers.

        :param employer: Словарь с данными работодателя из API hh.ru
        """
        query = """
        INSERT INTO employers (employer_id, name, url)
        VALUES (%s, %s, %s)
        ON CONFLICT DO NOTHING;
        """
        self.cur.execute(query, (employer['id'], employer['name'], employer['alternate_url']))

    def insert_vacancy(self, vacancy: dict, employer_id: int) -> None:
        """
        Вставляет вакансию в таблицу vacancies с привязкой к работодателю.

        :param vacancy: Словарь с данными вакансии из API hh.ru
        :param employer_id: Идентификатор работодателя
        """
        salary_from = vacancy.get("salary", {}).get("from") if vacancy.get("salary") else None
        salary_to = vacancy.get("salary", {}).get("to") if vacancy.get("salary") else None

        query = """
        INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, url)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING;
        """
        self.cur.execute(query, (vacancy["id"], employer_id, vacancy["name"], salary_from, salary_to, vacancy["alternate_url"]))

    def get_companies_and_vacancies_count(self) -> List[Tuple]:
        """
        Получает список всех компаний и количество вакансий у каждой компании.

        :return: Список кортежей (название компании, количество вакансий)
        """
        self.cur.execute("""
            SELECT e.name, COUNT(v.vacancy_id)
            FROM employers e
            LEFT JOIN vacancies v ON e.employer_id = v.employer_id
            GROUP BY e.name;
        """)
        return self.cur.fetchall()

    def get_all_vacancies(self) -> List[Tuple]:
        """
        Получает список всех вакансий с информацией о компании, названии, зарплате и ссылке.

        :return: Список кортежей (название компании, название вакансии, зарплата от, зарплата до, ссылка)
        """
        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.employer_id;
        """)
        return self.cur.fetchall()

    def get_avg_salary(self) -> float:
        """
        Получает среднюю зарплату по всем вакансиям.

        :return: Среднее значение зарплаты
        """
        self.cur.execute("""
            SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2.0)
            FROM vacancies
            WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL;
        """)
        return self.cur.fetchone()[0]

    def get_vacancies_with_higher_salary(self) -> List[Tuple]:
        """
        Получает список вакансий, у которых средняя зарплата выше средней по всем вакансиям.

        :return: Список вакансий с зарплатой выше средней
        """
        avg_salary = self.get_avg_salary()
        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.employer_id
            WHERE (COALESCE(salary_from, 0) + COALESCE(salary_to, 0))/2 > %s;
        """, (avg_salary,))
        return self.cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple]:
        """
        Получает список вакансий, в названии которых есть заданное ключевое слово.

        :param keyword: Ключевое слово для поиска в названии вакансии
        :return: Список вакансий с совпадением по ключевому слову
        """
        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.employer_id
            WHERE v.title ILIKE %s;
        """, (f"%{keyword}%",))
        return self.cur.fetchall()

    def close(self) -> None:
        """Закрывает курсор и соединение с базой данных."""
        self.cur.close()
        self.conn.close()
