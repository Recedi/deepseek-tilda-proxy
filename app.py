from flask import Flask, request, jsonify
import requests
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Эта строка разрешает запросы с вашего сайта на Tilda

DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY')
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

@app.route('/proxy', methods=['POST'])
def proxy():
    if not DEEPSEEK_API_KEY:
        return jsonify({"error": "Server configuration error"}), 500

    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "Invalid request. 'message' field is required."}), 400

    user_message = data['message']

    headers = {
        'Authorization': f'Bearer {DEEPSEEK_API_KEY}',
        'Content-Type': 'application/json',
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "Ты полезный и дружелюбный ИИ-ассистент, который отвечает кратко и по делу."},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.7,
        "max_tokens": 1000,
    }

    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        deepseek_response = response.json()
        ai_answer = deepseek_response['choices'][0]['message']['content']
        return jsonify({"response": ai_answer})
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к DeepSeek: {e}")
        if e.response:
            print(f"Ответ DeepSeek: {e.response.text}")
        return jsonify({"error": "Не удалось получить ответ от ИИ"}), 500
    except Exception as e:
        print(f"Неизвестная ошибка: {e}")
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)