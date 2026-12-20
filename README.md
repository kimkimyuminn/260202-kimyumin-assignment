# 분수 탐구실

초등학교 3학년이 분수를 그림으로 탐구하는 Streamlit 앱입니다.
로그인이나 서버 설정 없이 바로 사용할 수 있습니다.

## 로컬 실행

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

브라우저가 열리면 별명을 선택하고 시작하면 됩니다.
기록은 창을 닫으면 사라집니다.

## Streamlit Cloud 배포

1. 이 저장소를 GitHub에 올립니다.
2. Streamlit Cloud에서 저장소와 `app.py`를 선택합니다.
3. 별도 비밀 설정 없이 배포합니다.

## 테스트

```bash
pytest -q
```
