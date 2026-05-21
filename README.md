🔍 분실물 자동 등록 시스템 (Automated Lost & Found System)
캡스톤디자인2 프로젝트
YOLOv8 객체 인식 모델과 Flask 웹 프레임워크를 활용한 지능형 분실물 자동 등록 및 관리 시스템입니다.

💡 프로젝트 소개 (Project Overview)
본 프로젝트는 캠퍼스 또는 공공장소에서 발생하는 분실물을 효율적으로 관리하기 위해 기획되었습니다.
사용자가 분실물 사진을 업로드하면, YOLOv8 기반의 인공지능 모델이 객체를 자동으로 인식하여 카테고리(예: 스마트폰, 지갑, 텀블러 등)를 분류하고 시스템에 등록합니다. 이를 통해 분실물 등록 절차를 간소화하고, 관리자의 업무 부담을 줄이며, 분실자가 물건을 빠르게 찾을 수 있도록 지원합니다.

🛠️ 기술 스택 (Tech Stack)
Backend & AI
Framework: Flask (Python)

AI/ML: YOLOv8 (Ultralytics)

Database: SQLite3

Computer Vision: OpenCV

Frontend
HTML5, CSS3

JavaScript (Vanilla)

📁 디렉토리 구조 (Directory Structure)
CAPSTONE_WEB/
├── app.py                  # Flask 애플리케이션 메인 실행 파일
├── init_db.py              # SQLite 데이터베이스 초기화 스크립트
├── best.pt                 # 커스텀 학습된 YOLOv8 모델 가중치 파일
├── requirements.txt        # 프로젝트 실행에 필요한 파이썬 패키지 목록
├── static/
│   └── uploads/            # 사용자가 업로드한 분실물 이미지가 저장되는 폴더 (.gitkeep)
└── templates/
├── index.html          # 사용자 메인 페이지 (분실물 조회 및 업로드)
└── admin.html          # 관리자 페이지 (분실물 관리 대시보드)

🚀 실행 방법 (How to Run)
1. 프로젝트 클론 및 폴더 이동
git clone https://github.com/NaHa01/Capstone_Web.git
cd Capstone_Web

2. 가상환경 생성 및 활성화 (권장)
Windows:
python -m venv venv
venv\Scripts\activate

Mac/Linux:
python3 -m venv venv
source venv/bin/activate

3. 필수 패키지 설치
pip install -r requirements.txt

4. 데이터베이스 초기화
최초 실행 시, 빈 데이터베이스(lost_items.db)를 생성하기 위해 아래 스크립트를 실행합니다.
python init_db.py

5. 서버 실행
python app.py

서버가 실행되면 브라우저를 열고 http://127.0.0.1:5000 에 접속하여 시스템을 확인할 수 있습니다.

⚙️ 주요 기능 (Key Features)
AI 기반 이미지 인식: 사용자가 사진을 업로드하면 YOLOv8 모델이 즉시 객체의 종류를 판별하여 태그를 생성합니다.

분실물 간편 등록: 인식된 정보를 바탕으로 날짜, 장소 등의 추가 정보만 입력하여 빠르게 분실물을 등록할 수 있습니다.

분실물 목록 조회: 현재 보관 중인 분실물 목록을 이미지와 함께 한눈에 확인할 수 있습니다.

관리자 모드 (/admin): 관리자가 등록된 분실물 정보를 수정하거나 반환 완료 처리할 수 있는 대시보드를 제공합니다.