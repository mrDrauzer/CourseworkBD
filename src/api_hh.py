import requests
from typing import Dict, List, Any

class HHApi:
    BASE_URL = "https://api.hh.ru"

    def __init__(self, employer_ids: List[int]):
        self.employer_ids = employer_ids

    def get_employer(self, employer_id: int) -> Dict[str, Any]:
        """Получение информации о работодателе по ID"""
        url = f"{self.BASE_URL}/employers/{employer_id}"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

    def get_vacancies(self, employer_id: int) -> List[Dict[str, Any]]:
        """Получение всех вакансий работодателя"""
        url = f"{self.BASE_URL}/vacancies"
        params = {"employer_id": employer_id, "per_page": 100}
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json().get("items", [])
