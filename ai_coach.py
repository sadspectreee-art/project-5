import os

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from google import genai
except ImportError:
    genai = None

if load_dotenv is not None:
    load_dotenv()


class AICoach:
    def __init__(self, model_name="gemini-3.5-flash"):
        self.model_name = model_name
        self.api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
        self.client = None

        if genai is not None and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as exc:
                print(f"\033[91mОшибка 503: не удалось инициализировать клиента Gemini ({exc}).\033[0m")
                self.client = None

    def ask(self, question):
        clean_question = question.strip()
        if not clean_question:
            return "Вопрос не должен быть пустым."

        if self.client is None:
            return "Ошибка 503: ИИ-тренер сейчас недоступен."

        prompt = (
            "Ты дружелюбный фитнес-тренер. Отвечай кратко, по делу и с заботой о безопасности "
            "на русском языке. Уточняй, что при боли или противопоказаниях лучше посоветоваться "
            f"с врачом.\n\nВопрос клиента: {clean_question}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            if response and response.text:
                return response.text.strip()
            return "Ошибка 503: ИИ-тренер не вернул ответ."
        except Exception as exc:
            return f"Ошибка 503: ИИ-тренер недоступен ({exc})."
