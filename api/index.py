import os
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

# Vercel에 설정한 환경 변수 가져오기
DATABASE_URL = os.environ.get('DATABASE_URL')

# 1. 계산 및 DB 저장 API
@app.route('/api/calculate', methods=['GET'])
def calculate():
    a = request.args.get('a')
    b = request.args.get('b')

    if a is None or b is None:
        return jsonify({"error": "유효한 숫자를 입력해주세요."}), 400

    try:
        num1 = float(a)
        num2 = float(b)
        sum_val = num1 + num2
    except ValueError:
        return jsonify({"error": "유효한 숫자를 입력해주세요."}), 400

    # DB에 입력값 저장 (INSERT)
    if DATABASE_URL:
        try:
            conn = psycopg2.connect(DATABASE_URL)
            cur = conn.cursor()
            cur.execute("INSERT INTO calculator_logs (num1, num2) VALUES (%s, %s)", (num1, num2))
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print("DB 저장 에러:", e)
            return jsonify({"error": "데이터베이스 저장 중 오류가 발생했습니다."}), 500

    return jsonify({"result": sum_val}), 200

# 2. 로그 확인 페이지
@app.route('/log', methods=['GET'])
@app.route('/api/log', methods=['GET']) # 프론트엔드 연결 방식에 따라 경로 조정
def show_log():
    if not DATABASE_URL:
        return "데이터베이스 연결 정보(DATABASE_URL)가 설정되지 않았습니다.", 500
        
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        # 최신 순으로 로그 가져오기
        cur.execute("SELECT num1, num2, created_at FROM calculator_logs ORDER BY created_at DESC")
        logs = cur.fetchall()
        cur.close()
        conn.close()
        
        # 브라우저에서 볼 수 있도록 HTML 표로 생성
        html = """
        <h2>계산기 사용 로그</h2>
        <table border='1' style='border-collapse: collapse; text-align: center;'>
            <tr>
                <th style='padding: 8px;'>숫자1</th>
                <th style='padding: 8px;'>숫자2</th>
                <th style='padding: 8px;'>계산 시간</th>
            </tr>
        """
        for log in logs:
            html += f"<tr><td style='padding: 8px;'>{log[0]}</td><td style='padding: 8px;'>{log[1]}</td><td style='padding: 8px;'>{log[2]}</td></tr>"
        html += "</table>"
        
        return html, 200
        
    except Exception as e:
        print("DB 조회 에러:", e)
        return "데이터베이스 조회 중 오류가 발생했습니다.", 500

if __name__ == '__main__':
    app.run(debug=True)