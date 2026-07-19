from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

import gemini_client
from questions import QUESTIONS

router = Router()


class Quiz(StatesGroup):
    active = State()


async def send_question(message: Message, qidx: int) -> None:
    question = QUESTIONS[qidx]
    builder = InlineKeyboardBuilder()
    for i, option in enumerate(question["options"]):
        builder.button(text=option, callback_data=f"ans:{qidx}:{i}")
    builder.button(text="🛑 Аяқтау", callback_data="finish")
    builder.adjust(1)
    text = f"Сұрақ {qidx + 1}/{len(QUESTIONS)}\n\n{question['question']}"
    await message.answer(text, reply_markup=builder.as_markup())


async def start_quiz(message: Message, state: FSMContext) -> None:
    await state.set_state(Quiz.active)
    await state.update_data(score=0, current=0, answers=[])
    await send_question(message, 0)


def fallback_summary(score: int, total: int) -> str:
    if total == 0:
        return "Ешбір сұраққа жауап берілмеді."
    ratio = score / total
    if ratio >= 0.8:
        return "Тамаша нәтиже! Claude Code-ты жақсы білесіз."
    if ratio >= 0.5:
        return "Жаман емес! Тағы да құжаттаманы қарап шығыңыз."
    return "Claude Code құжаттамасын оқып, тағы бір рет байқап көріңіз."


async def show_results(message: Message, score: int, answers: list, early: bool) -> None:
    total = len(answers)

    lines = []
    for i, a in enumerate(answers, start=1):
        if a["is_correct"]:
            lines.append(f"{i}. ✅ {a['question']}")
        else:
            lines.append(f"{i}. ❌ {a['question']}\n   Дұрыс жауап: {a['correct_text']}")
    breakdown = "\n".join(lines) if lines else "Сұрақтарға жауап берілмеді."

    summary = gemini_client.get_final_summary(score, total) if total else None
    if not summary:
        summary = fallback_summary(score, total)

    header = "Квиз мерзімінен бұрын аяқталды." if early else "Квиз аяқталды!"

    builder = InlineKeyboardBuilder()
    builder.button(text="Тағы бастау", callback_data="quiz_start")
    await message.answer(
        f"{header}\nНәтиже: {score}/{total}\n\n{breakdown}\n\n{summary}",
        reply_markup=builder.as_markup(),
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text="Квизді бастау", callback_data="quiz_start")
    await message.answer(
        "Сәлем! Бұл — Claude Code туралы 10 сұрақтан тұратын квиз-бот.\n"
        "Бастау үшін төмендегі батырманы басыңыз немесе /quiz жіберіңіз.",
        reply_markup=builder.as_markup(),
    )


@router.message(Command("quiz"))
async def cmd_quiz(message: Message, state: FSMContext) -> None:
    await start_quiz(message, state)


@router.callback_query(F.data == "quiz_start")
async def cb_quiz_start(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await start_quiz(callback.message, state)


@router.callback_query(Quiz.active, F.data == "finish")
async def cb_finish(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    score = data.get("score", 0)
    answers = data.get("answers", [])
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await show_results(callback.message, score, answers, early=True)


@router.callback_query(Quiz.active, F.data.startswith("ans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    current = data.get("current", 0)
    score = data.get("score", 0)
    answers = data.get("answers", [])

    _, qidx_str, opt_str = callback.data.split(":")
    qidx = int(qidx_str)
    opt = int(opt_str)

    if qidx != current:
        await callback.answer("Бұл сұрақ ескірген.")
        return

    await callback.answer()

    question = QUESTIONS[qidx]
    is_correct = opt == question["correct"]
    if is_correct:
        score += 1

    correct_text = question["options"][question["correct"]]
    answers.append(
        {
            "question": question["question"],
            "is_correct": is_correct,
            "correct_text": correct_text,
        }
    )

    explanation = gemini_client.get_explanation(question["question"], correct_text, is_correct)
    if not explanation:
        explanation = question["explanation"]

    result_line = "✅ Дұрыс!" if is_correct else f"❌ Қате. Дұрыс жауап: {correct_text}"
    await callback.message.edit_text(
        f"{callback.message.text}\n\n{result_line}\n{explanation}",
        reply_markup=None,
    )

    next_q = qidx + 1
    if next_q >= len(QUESTIONS):
        await state.clear()
        await show_results(callback.message, score, answers, early=False)
    else:
        await state.update_data(score=score, current=next_q, answers=answers)
        await send_question(callback.message, next_q)
