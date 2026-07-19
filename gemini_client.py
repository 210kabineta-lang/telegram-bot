import logging

import google.generativeai as genai

import config

logger = logging.getLogger(__name__)

_model = None

if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY)
    _model = genai.GenerativeModel(config.GEMINI_MODEL)


def _generate(prompt: str) -> str | None:
    if _model is None:
        return None
    try:
        response = _model.generate_content(prompt)
        text = (response.text or "").strip()
        return text or None
    except Exception:
        logger.exception("Gemini API сұранысы сәтсіз аяқталды")
        return None


def get_explanation(question: str, correct_answer: str, is_correct: bool) -> str | None:
    prompt = (
        "Сен Claude Code туралы квиз жүргізіп жатқан Telegram ботсың. "
        f"Сұрақ: \"{question}\". Дұрыс жауап: \"{correct_answer}\". "
        f"Пайдаланушы {'дұрыс' if is_correct else 'қате'} жауап берді. "
        "Қазақ тілінде, 1-2 сөйлеммен, қысқа әрі анық түсініктеме бер."
    )
    return _generate(prompt)


def get_final_summary(score: int, total: int) -> str | None:
    prompt = (
        f"Пайдаланушы Claude Code туралы {total} сұрақтан тұратын квизде "
        f"{score}/{total} ұпай жинады. Қазақ тілінде, 1-2 сөйлеммен, "
        "ынталандырушы қысқа қорытынды пікір жаз."
    )
    return _generate(prompt)
