# 분수 탐구실

초등학교 3학년이 분수를 그림으로 살펴보는 Streamlit 웹앱의 0차 공통 뼈대입니다.
휴대전화나 태블릿에서 큰 버튼으로 쓸 수 있고, 화면 문구는 쉬운 한국어로 적었습니다.

## 처음 실행하는 순서

1. 교사 비밀번호 설정
   - `.streamlit/secrets.toml`을 만들고 `teacher_password = "안전한-비밀번호"`를 추가합니다.
   - Streamlit Community Cloud에서는 앱의 **Advanced settings → Secrets**에 같은 키와 값을 넣습니다.
   - 키가 없으면 교사 화면에 “관리자 설정이 필요해요” 안내가 나오며 비밀번호 값은 표시하지 않습니다.
2. 학급 만들기
   - 교사 도구에서 비밀번호로 로그인한 뒤 “새 반 만들기”를 사용합니다.
   - 반을 만든 다음 생성된 반 코드를 학생에게 안내합니다.
3. 학생 가입
   - 학생은 반 코드와 번호를 입력하고 PIN 네 자리와 별명, 아바타를 설정합니다.
   - 처음 쓰는 번호는 가입 화면으로 이동하고, 이미 가입한 번호는 올바른 PIN을 입력해야 들어갈 수 있습니다.

## 로컬 실행 방법

1. Python 3.10 이상을 설치합니다.
2. 저장소 폴더에서 터미널을 열고 아래 명령을 실행합니다.

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```

3. Supabase 정보를 넣지 않으면 개발용 메모리 모드로 열립니다. 이 모드에서 반을 만들고,
   학생 가입·작품 저장·문제 풀기 화면을 확인할 수 있습니다. 메모리 모드 자료는 앱이
   다시 시작되면 사라집니다.
4. 테스트는 `pytest -q`로 실행합니다.

## Supabase 설정

1. Supabase에서 프로젝트를 만들고 SQL Editor에서 저장소의 `supabase_schema.sql`을 실행합니다.
2. `.streamlit/secrets.toml.example`을 복사해 `.streamlit/secrets.toml`로 이름을 바꿉니다.
3. `url`, `key`, `teacher_password` 값을 채웁니다. 배포 앱은 서버에서만 사용하는
   `service_role` 키를 secrets에 보관하세요. 키나 비밀번호를 코드, 저장소, 학생 화면에
   넣지 마세요. service role 키는 RLS를 우회하므로 외부에 절대로 공개하지 않습니다.

```toml
[supabase]
url = "https://내-프로젝트.supabase.co"
key = "내-service-role-키"

teacher_password = "안전한-교사-비밀번호"
```

`.streamlit/secrets.toml`은 Git에 올리지 않습니다. 실제 키가 들어간 파일을 공유하거나
커밋하지 마세요. 데이터베이스 테이블에는 학생 실명과 학교 이름을 넣지 않습니다.

## Streamlit Community Cloud 배포

1. 코드를 GitHub 저장소에 올립니다.
2. [share.streamlit.io](https://share.streamlit.io/)에서 저장소를 연결합니다.
3. 앱 파일 경로로 `app.py`를 선택해 배포합니다.
4. 앱 설정의 **Advanced settings → Secrets**에 위 `secrets.toml` 내용을 붙여 넣습니다.
   키와 교사 비밀번호는 GitHub 파일이 아니라 이 칸에만 둡니다.
5. 배포된 앱에서 새 반을 만든 뒤, 반 코드와 학생 번호를 안내합니다.

## 설계 결정

- 초등학교 3학년용 기본 범위는 분모 2~10이고, 명세의 상한에 맞춰 11과 12도 허용합니다.
  12보다 큰 분모는 내지 않습니다.
- 수업 반의 학생 수를 확인하고 번호를 제한하기 위해 `classes.student_count`를 추가했습니다.
- PIN은 PBKDF2-SHA256과 무작위 salt로 해시해 저장합니다. 번호와 실명을 잇는 표는 앱에
  넣지 않습니다.
- 교사가 새 반을 만들면 7개 학습 방을 처음에는 모두 엽니다. 검증용 `sample_room`은
  언제나 방 지도에 표시합니다.
- 미완성 일곱 방은 이름·주제·말풍선 자리와 공통 모드/이동 UI만 두었습니다. 실제 학습
  활동과 채점·오개념 판별은 다음 단계에서 만듭니다.
- 브라우저 조작은 npm 빌드가 필요 없는 HTML/SVG/JavaScript 컴포넌트로 만들었습니다.
- Supabase RLS를 켜고 브라우저용 공개 키 정책은 만들지 않았습니다. Streamlit 서버에서
  secrets로 읽는 service role 키로만 DB에 접근합니다.

## 지금 들어 있는 것

- 학생 로그인/첫 가입(반 코드, 번호, PIN, 별명, SVG 아바타), 교사 비밀번호 진입
- 반 만들기, 방 열기/닫기, PIN 다시 설정, 번호만 담은 CSV 내려받기
- 7개 준비 중 방과 원 조각을 칠하는 검증용 방
- 검증용 방에서 컴포넌트 조작 → Python 숫자 표시 → 작품 저장 → 저장 작품 풀이 → 활동 기록
- Supabase SQL, 개발용 메모리 저장소, 분수 범위 검사, 오개념 코드, 단위 테스트

## 방 2·3 고정 문제 JSON

- `data/problems/fraction_workshop.json`
- `data/problems/unit_fraction_shop.json`
- 각 항목은 `id`, `type`, `difficulty`, `parts/n`, `filled/k`, `shape`(방 2만),
  `fractions` 배열을 사용합니다.
- 분모는 2~10만 허용하고 덧셈·뺄셈식은 문제에 넣지 않습니다.
- 교사가 문제를 추가할 때 위 형식을 유지하고 분수 생성 범위를 넘지 않게 확인합니다.

## 알려진 한계와 다음 단계

- 검증용 방 외 7개 방의 학습 콘텐츠, 실제 추론 기반 오개념 진단, 학생 작품 광장과 친구
  작품 공유 권한은 아직 만들지 않았습니다.
- 메모리 모드는 개발 화면 확인 전용입니다. 실제 수업 자료는 Supabase를 설정해야 하고,
  수업 중 네트워크나 Supabase에 문제가 생기면 저장/불러오기가 실패할 수 있습니다.
- Streamlit Community Cloud 무료 앱은 한동안 사용하지 않으면 잠들 수 있고, 첫 접속이
  늦어질 수 있습니다. 무료 호스팅은 동시 접속량과 자원이 제한되므로 학급 전체 사용 전에
  실제 태블릿과 동시 접속으로 확인해야 합니다.
- 교사 비밀번호는 하나의 앱 비밀번호입니다. 학교 계정 연동이나 비밀번호 변경 화면은
  포함하지 않았습니다.
