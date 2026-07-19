# Claude Code квиз-боты

Claude Code туралы 10 сұрақтан тұратын Telegram квиз-боты. Python 3.11+, aiogram 3,
жауаптарға түсініктеме мен қорытынды пікірді Gemini API генерациялайды (қолжетімсіз
болса — дайын мәтінге fallback жасайды).

## Локальде іске қосу

1. Тәуелділіктерді орнату:
   ```
   pip install -r requirements.txt
   ```
2. `.env.example`-ді `.env`-ге көшіріп, нақты кілттерді қою:
   ```
   BOT_TOKEN=осы_жерге_telegram_бот_токені
   GEMINI_API_KEY=осы_жерге_gemini_api_кілті
   GEMINI_MODEL=gemini-2.5-flash
   ```
3. Ботты іске қосу:
   ```
   python main.py
   ```
4. Telegram-да ботпен `/start` жазып, "Квизді бастау" батырмасын басыңыз.

`.env` файлы `.gitignore`-ге қосылған — ол ешқашан GitHub-қа кетпейді.

## Railway-ге деплой

1. Осы жобаны GitHub репозиторийіне push жасаңыз (`.env` кірмейді, себебі
   `.gitignore`-де).
2. Railway-де жаңа жоба ашып, сол GitHub репозиторийін қосыңыз (Deploy from GitHub repo).
3. Railway жобаның Settings → Variables бөлімінде мына айнымалыларды қолмен қосыңыз:
   - `BOT_TOKEN`
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL` (міндетті емес, әдепкі: `gemini-2.5-flash`)
4. Railway `requirements.txt` пен `Procfile`-ды автоматты танып, `worker: python main.py`
   процесін іске қосады (polling режимі, сыртқы порт қажет емес).
5. Деплой аяқталған соң Telegram-да ботпен сөйлесіп тексеріңіз.

## Жоба құрылымы

- `main.py` — botты іске қосу нүктесі (polling).
- `config.py` — орта айнымалыларын оқу (`BOT_TOKEN`, `GEMINI_API_KEY`, `GEMINI_MODEL`).
- `questions.py` — 10 сұрақ, нұсқалар, дұрыс жауап және fallback түсініктеме.
- `gemini_client.py` — Gemini API арқылы түсініктеме/қорытынды генерациялау.
- `handlers/quiz.py` — квиздің FSM логикасы (сессия ішінде, дерекқорсыз).
