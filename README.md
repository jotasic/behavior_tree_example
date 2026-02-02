# Behavior Tree 학습 프로젝트

Behavior Tree(행동 트리)의 개념과 py-trees 패키지 사용법을 학습하기 위한 예제 프로젝트입니다.

## 프로젝트 구조

```
behavior_tree_example/
├── docs/                           # 학습 문서
│   ├── 01_behavior_tree_개념.md    # BT 기본 개념
│   ├── 02_state_machine_비교.md    # FSM과의 비교
│   └── 03_py_trees_사용법.md       # py-trees 사용법
├── examples/                       # 예제 코드
│   ├── 01_basic_tree.py           # 기본 트리 구성
│   ├── 02_blackboard_usage.py     # Blackboard 활용
│   ├── 03_robot_behavior.py       # 로봇 청소기 AI
│   ├── 04_game_ai.py              # 게임 NPC AI
│   └── 05_practical_example.py    # 실전 예제 (동적 트리)
├── pyproject.toml                  # 프로젝트 설정
└── README.md
```

## 환경 설정

### 요구사항
- Python 3.12+
- uv (패키지 매니저)

### 설치

```bash
# 저장소 클론
git clone <repository-url>
cd behavior_tree_example

# 의존성 설치
uv sync
```

## 예제 실행

```bash
# 기본 트리 예제
uv run python examples/01_basic_tree.py

# Blackboard 사용 예제
uv run python examples/02_blackboard_usage.py

# 로봇 청소기 AI
uv run python examples/03_robot_behavior.py

# 게임 NPC AI
uv run python examples/04_game_ai.py

# 실전 예제 (작업 스케줄러)
uv run python examples/05_practical_example.py

# 인터랙티브 모드 (사용자 입력으로 제어)
uv run python examples/05_practical_example.py -i
```

## 학습 문서

1. **[Behavior Tree 개념](docs/01_behavior_tree_개념.md)**
   - BT의 정의와 특징
   - 노드 타입 (Composite, Decorator, Leaf)
   - Tick 메커니즘
   - 활용 예시

2. **[State Machine 비교](docs/02_state_machine_비교.md)**
   - FSM vs BT 구조적 차이
   - 전이 복잡도 분석
   - 사용 시나리오 비교
   - 하이브리드 접근법

3. **[py-trees 사용법](docs/03_py_trees_사용법.md)**
   - 커스텀 노드 작성법 (메서드 호출 순서, 템플릿)
   - 기본 API 사용법
   - Blackboard 데이터 공유
   - 시각화 도구
   - 모범 사례

## 의존성

- [py-trees](https://py-trees.readthedocs.io/) - Python Behavior Tree 라이브러리
- [ruff](https://docs.astral.sh/ruff/) - Python 린터/포매터

## 라이선스

MIT License
