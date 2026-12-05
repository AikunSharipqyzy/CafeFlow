import os
import requests
from flask import Blueprint, jsonify, render_template, request
from app.daos.dish_dao import load_dishes, get_dish_category_by_id
from app.models.dish import Dish

main = Blueprint("main", __name__)

CANDIDATE_MODELS = [
    "gemini-flash-lite-latest",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-2.5-flash",
]


def build_menu_context():
    dishes = Dish.query.filter_by(is_active=True).all()
    if not dishes:
        return "Меню временно пустое."

    lines = []
    for d in dishes:
        cat_name = d.dishCategory.name if getattr(d, "dishCategory", None) else ""
        unit_label = d.unit.value if getattr(d, "unit", None) else ""
        price_val = int(d.price) if float(d.price).is_integer() else d.price
        cat_part = f" [{cat_name}]" if cat_name else ""
        unit_part = f" ({unit_label})" if unit_label else ""
        desc_part = f" — {d.description.strip()}" if d.description else ""
        lines.append(f"-{cat_part} {d.name}: {price_val} ₸{unit_part}{desc_part}")
    return "\n".join(lines)


@main.route("/")
def home():
    return render_template("main/home.html")


@main.route("/menu")
def menu():
    dish_cate = request.args.get("dishCate")
    current_cate = get_dish_category_by_id(dish_cate) if dish_cate else None
    dishes = load_dishes(dish_cate)
    return render_template("main/menu.html", dishes=dishes, current_cate=current_cate)


@main.route("/api/ai-chat", methods=["POST"])
def ai_chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    if not user_message:
        return jsonify({"error": "Сообщение не может быть пустым"}), 400

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "Не задан GEMINI_API_KEY в окружении"}), 500

    menu_text = build_menu_context()

    system_instruction = (
        "Ты вежливый и полезный ИИ-ассистент кофейни CAFE. "
        "Отвечай на том языке, на котором обращается пользователь (русский или казахский). "
        "Помогай выбрать напитки, десерты и блюда, подсказывай цены, состав и сочетания. "
        "Предлагай только те позиции, которые есть в актуальном меню ниже. "
        "Если блюда нет в меню, честно скажи об этом и предложи похожие варианты из меню. "
        "Отвечай кратко, дружелюбно и понятно.\n\n"
        f"АКТУАЛЬНОЕ МЕНЮ:\n{menu_text}"
    )

    payload = {
        "system_instruction": {
            "parts": [{"text": system_instruction}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_message}]
            }
        ],
        "generationConfig": {
            "temperature": 0.5,
            "maxOutputTokens": 350,
        },
    }

    last_error = "Не удалось получить ответ от Gemini API"

    for model_name in CANDIDATE_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            resp = requests.post(
                url,
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=(5, 20),
            )
            if resp.status_code == 404:
                last_error = f"Модель {model_name} не найдена (404)"
                continue

            resp.raise_for_status()
            result = resp.json()

            candidates = result.get("candidates") or []
            parts = (
                candidates[0]
                .get("content", {})
                .get("parts", [])
                if candidates
                else []
            )
            reply = "".join(p.get("text", "") for p in parts).strip()

            if not reply:
                reply = "Извините, не удалось сформировать ответ. Попробуйте переформулировать вопрос."

            return jsonify({"reply": reply, "model": model_name})

        except requests.exceptions.Timeout:
            last_error = f"Таймаут ожидания ответа от Gemini API ({model_name})"
            continue
        except requests.exceptions.HTTPError as e:
            try:
                err_detail = resp.json().get("error", {}).get("message", str(e))
            except Exception:
                err_detail = str(e)
            last_error = f"Ошибка Gemini API ({model_name}): {err_detail}"
            if resp.status_code in (401, 403):
                break
        except requests.exceptions.RequestException as e:
            last_error = f"Ошибка соединения с Gemini API: {str(e)}"
            break

    return jsonify({"error": last_error}), 502