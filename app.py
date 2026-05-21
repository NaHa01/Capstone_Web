import cv2
import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, Response, request, jsonify
from ultralytics import YOLO

app = Flask(__name__)

# ==========================================
# 1. AI 모델 및 이름표 세팅 (앙상블 시스템 장착)
# ==========================================
model_custom = YOLO('best.pt')   # 내가 직접 학습시킨 완벽한 2종 모델 (안경, 에어팟)
model_pre = YOLO('yolov8m.pt')   # 기본 모델 (나머지 13종 담당)

names_custom = {
    0: "Glasses", 
    1: "Airpods"
}

names_pre = {
    24: "Backpack", 25: "Umbrella", 26: "Handbag", 28: "Suitcase",
    39: "Bottle", 41: "Cup", 63: "Laptop", 64: "Mouse",
    66: "Keyboard", 67: "Cell Phone", 73: "Book", 74: "Clock", 77: "Teddy Bear"
}

# 2. 카메라 세팅
camera = cv2.VideoCapture(0)
latest_detection = None
latest_frame = None

def generate_frames():
    global latest_detection, latest_frame
    while True:
        success, frame = camera.read()
        if not success:
            break

        current_detection = None

        # [1번 모델] 커스텀 모델로 안경, 에어팟 먼저 탐지
        results_c = model_custom(frame, stream=True, conf=0.6)
        for r in results_c:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                if cls_id in names_custom:
                    name = names_custom[cls_id]
                    conf = int(box.conf[0] * 100)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, f"{name} ({conf}%)", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    current_detection = {"name": name, "confidence": conf}

        # [2번 모델] 모델로 나머지 13종 이어서 탐지
        results_p = model_pre(frame, stream=True, conf=0.6)
        for r in results_p:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                if cls_id in names_pre:
                    name = names_pre[cls_id]
                    conf = int(box.conf[0] * 100)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, f"{name} ({conf}%)", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    current_detection = {"name": name, "confidence": conf}

        latest_detection = current_detection
        latest_frame = frame.copy()

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


# ==========================================
# 라우팅 (웹페이지 화면 전환 및 기능 연결)
# ==========================================

# 1. 일반 사용자 메인 화면 (검색 기능 포함)
@app.route('/')
def home():
    search_query = request.args.get('q', '')
    
    conn = sqlite3.connect('lost_items.db')
    conn.row_factory = sqlite3.Row  
    cursor = conn.cursor()
    
    if search_query:
        cursor.execute("SELECT * FROM items WHERE item_name LIKE ? ORDER BY registered_at DESC", ('%' + search_query + '%',))
    else:
        cursor.execute("SELECT * FROM items ORDER BY registered_at DESC")
        
    items = cursor.fetchall()
    conn.close()
    
    return render_template('index.html', items=items, query=search_query)

# 2. 관리자 페이지 화면 (관리용 리스트 포함)
@app.route('/admin')
def admin():
    conn = sqlite3.connect('lost_items.db')
    conn.row_factory = sqlite3.Row  
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items ORDER BY registered_at DESC")
    items = cursor.fetchall()
    conn.close()
    
    return render_template('admin.html', items=items)

# 3. 실시간 카메라 영상 전송
@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# 4. 카메라 촬영 및 DB 등록
@app.route('/capture', methods=['POST'])
def capture():
    global latest_detection, latest_frame
    if latest_detection and latest_frame is not None:
        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
        filepath = os.path.join('static', 'uploads', filename)
        
        cv2.imwrite(filepath, latest_frame)
        
        conn = sqlite3.connect('lost_items.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO items (item_name, confidence, image_path) VALUES (?, ?, ?)",
                       (latest_detection['name'], latest_detection['confidence'], filepath))
        conn.commit()
        conn.close()
        
        return jsonify({"status": "success", "message": f"[{latest_detection['name']}] 분실물이 DB에 성공적으로 등록되었습니다!"})
    else:
        return jsonify({"status": "fail", "message": "카메라에 물건이 인식되지 않았습니다. 다시 비춰주세요."})

# 5. 수동 사진 등록 기능 (관리자 전용)
@app.route('/manual_upload', methods=['POST'])
def manual_upload():
    if 'file' not in request.files:
        return "파일이 없습니다.", 400
    
    file = request.files['file']
    custom_name = request.form.get('custom_name', '수동등록_분실물') 
    
    if file.filename == '':
        return "선택된 파일이 없습니다.", 400

    filename = datetime.now().strftime("%Y%m%d_%H%M%S") + "_manual.jpg"
    filepath = os.path.join('static', 'uploads', filename)
    file.save(filepath)

    conn = sqlite3.connect('lost_items.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (item_name, confidence, image_path) VALUES (?, ?, ?)",
                   (custom_name, 100, filepath))
    conn.commit()
    conn.close()

    return "<script>alert('수동으로 완벽하게 등록되었습니다!'); window.location.href='/admin';</script>"

# 6. 분실물 개별 삭제 (관리자 전용)
@app.route('/delete', methods=['POST'])
def delete():
    filepath = request.form.get('filepath')
    
    if filepath and os.path.exists(filepath):
        os.remove(filepath)
        
    conn = sqlite3.connect('lost_items.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE image_path=?", (filepath,))
    conn.commit()
    conn.close()
    
    return "<script>alert('삭제되었습니다!'); window.location.href='/admin';</script>"

# 7. 전체 데이터 초기화 (관리자 비상버튼)
@app.route('/reset', methods=['POST'])
def reset():
    conn = sqlite3.connect('lost_items.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items")
    conn.commit()
    conn.close()
    
    folder = os.path.join('static', 'uploads')
    if os.path.exists(folder):
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
                
    return "<script>alert('모든 데이터가 초기화되었습니다!'); window.location.href='/admin';</script>"

if __name__ == '__main__':
    app.run(debug=True, port=5000)