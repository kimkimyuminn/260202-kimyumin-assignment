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

## 고정 문제 JSON 스키마

- 분수 공방: `data/problems/fraction_workshop.json`
- 단위분수 가게: `data/problems/unit_fraction_shop.json`
- 각 항목은 `id`, `type`, `difficulty`, `fractions`를 기본으로 합니다.
- 분수 공방 항목에는 `parts`, `filled`, `shape`를 넣고 분모는 2~10입니다.
- 단위분수 가게 항목에는 `n`, `k`를 넣고 2~10 범위의 `n`을 사용합니다.
- 새 문제는 `is_allowed_problem()`을 통과해야 앱에서 출제됩니다.
