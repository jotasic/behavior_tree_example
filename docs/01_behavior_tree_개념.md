# Behavior Tree (행동 트리) 개념

## 1. Behavior Tree란?

**Behavior Tree (BT)**는 자율 에이전트의 의사결정 로직을 모델링하기 위한 수학적 모델이자 계층적 자료구조입니다. 원래 게임 AI 분야에서 NPC(Non-Player Character)의 행동을 제어하기 위해 개발되었으며, 현재는 로보틱스, 자율주행, 드론 제어 등 다양한 AI 시스템에서 널리 사용됩니다.

### 1.1 핵심 특징

- **모듈성 (Modularity)**: 각 행동이 독립적인 노드로 캡슐화되어 재사용 가능
- **계층적 구조 (Hierarchical Structure)**: 트리 구조로 복잡한 행동을 단순한 행동들의 조합으로 표현
- **반응성 (Reactivity)**: 환경 변화에 즉각적으로 대응 가능
- **확장성 (Scalability)**: 새로운 행동을 쉽게 추가하고 기존 트리에 통합 가능

## 2. Behavior Tree의 구성 요소

### 2.1 노드 타입

Behavior Tree는 크게 4가지 타입의 노드로 구성됩니다:

```
                    [Root]
                       │
              ┌────────┴────────┐
              │                 │
        [Composite]       [Decorator]
              │                 │
    ┌─────────┼─────────┐      │
    │         │         │      │
[Action]  [Action]  [Condition] [Action]
```

#### 2.1.1 Leaf Nodes (잎 노드)

**Action (행동 노드)**
- 실제 작업을 수행하는 노드
- 예: 이동하기, 공격하기, 대기하기
- 반환값: `SUCCESS`, `FAILURE`, `RUNNING`

**Condition (조건 노드)**
- 조건을 검사하는 노드
- 예: 적이 보이는가?, 체력이 낮은가?
- 반환값: `SUCCESS` (조건 만족), `FAILURE` (조건 불만족)

#### 2.1.2 Composite Nodes (복합 노드)

**Sequence (순차 노드)** `→`
- 자식 노드들을 순서대로 실행
- 모든 자식이 성공해야 성공
- 하나라도 실패하면 즉시 실패 반환

```
Sequence [→]
    ├── 문 열기 (SUCCESS) ✓
    ├── 방 들어가기 (SUCCESS) ✓
    └── 문 닫기 (SUCCESS) ✓
    = 전체 SUCCESS
```

**Selector (선택 노드)** `?`
- 자식 노드들 중 하나가 성공할 때까지 시도
- 하나라도 성공하면 즉시 성공 반환
- 모든 자식이 실패해야 실패

```
Selector [?]
    ├── 정문으로 입장 (FAILURE) ✗
    ├── 후문으로 입장 (FAILURE) ✗
    └── 창문으로 입장 (SUCCESS) ✓
    = 전체 SUCCESS
```

**Parallel (병렬 노드)** `⇉`
- 모든 자식 노드를 동시에 실행
- 성공/실패 정책에 따라 결과 결정
- 예: 이동하면서 동시에 주변 감시

#### 2.1.3 Decorator Nodes (데코레이터 노드)

단일 자식 노드의 행동을 수정하는 노드:

| 데코레이터 | 설명 |
|-----------|------|
| **Inverter** | 자식의 결과를 반전 (SUCCESS ↔ FAILURE) |
| **Succeeder** | 항상 SUCCESS 반환 |
| **Repeat** | 자식을 N번 반복 실행 |
| **Retry** | 실패 시 N번까지 재시도 |
| **Timeout** | 제한 시간 내에 완료되지 않으면 FAILURE |

### 2.2 Composite vs Decorator: 핵심 차이점

자식 개수의 차이(N개 vs 1개)는 표면적인 차이일 뿐, **핵심적인 차이는 목적과 역할**입니다.

#### 비교표

| 구분 | Composite (복합 노드) | Decorator (데코레이터 노드) |
|------|----------------------|---------------------------|
| **목적** | 자식들의 **실행 흐름 제어** | 자식의 **결과/동작 수정** |
| **자식 수** | 여러 개 (N개) | 1개 |
| **핵심 역할** | "무엇을 실행할지" 결정 | "어떻게 실행할지" 변경 |
| **비유** | 관리자 (팀원들에게 일 분배) | 래퍼 (기존 기능에 부가 기능 추가) |

#### Composite - 흐름 제어자

자식들 **사이의 관계와 실행 순서**를 정의합니다:

```
Sequence: "모든 자식을 순서대로 실행해라"
Selector: "성공하는 자식을 찾아라"
Parallel: "모든 자식을 동시에 실행해라"
```

#### Decorator - 동작 수정자

단일 자식의 **동작 방식을 변형**합니다:

```
Inverter:  결과 뒤집기 (SUCCESS ↔ FAILURE)
Repeat:    N번 반복하기
Timeout:   시간 제한 걸기
Retry:     실패 시 재시도
```

#### 실제 트리에서의 역할 이해

```
Selector [?]                    ← Composite: 여러 옵션 중 선택
├── Sequence [→]                ← Composite: 순차 실행
│   ├── Retry(3회)              ← Decorator: 재시도 로직 추가
│   │   └── 서버 연결            ← Leaf: 실제 작업
│   └── 데이터 전송
└── Timeout(5초)                ← Decorator: 시간 제한 추가
    └── 로컬 저장
```

**Decorator는 기존 노드를 감싸서 부가 기능을 추가**하는 래퍼(wrapper) 역할입니다.
Python의 함수 데코레이터와 개념이 유사합니다:

```python
# Python decorator와 BT Decorator의 유사성
@retry(3)      # ← BT의 Retry Decorator와 동일한 개념
@timeout(5)    # ← BT의 Timeout Decorator와 동일한 개념
def connect_to_server():
    ...
```

### 2.3 노드 상태 (Tick Status)

모든 노드는 실행(tick) 시 다음 세 가지 상태 중 하나를 반환합니다:

| 상태 | 설명 |
|------|------|
| `SUCCESS` | 작업이 성공적으로 완료됨 |
| `FAILURE` | 작업이 실패함 |
| `RUNNING` | 작업이 아직 진행 중 (다음 tick에서 계속) |

## 3. Behavior Tree의 실행 메커니즘

### 3.1 Tick (틱)

Behavior Tree는 **tick** 메커니즘으로 실행됩니다:

1. 루트 노드에서 시작하여 트리를 순회
2. 각 노드는 tick을 받으면 자신의 로직 실행
3. 상태를 부모 노드에게 반환
4. 일정 주기(예: 매 프레임, 100ms마다)로 반복

```python
while running:
    status = root.tick()  # 루트에서 시작하여 전체 트리 실행
    sleep(tick_interval)
```

### 3.2 Blackboard (블랙보드)

노드 간 데이터를 공유하기 위한 중앙 저장소:

```
┌─────────────────────────────────┐
│           Blackboard            │
├─────────────────────────────────┤
│  target_position: (10, 20)      │
│  enemy_detected: True           │
│  health: 75                     │
│  current_state: "patrol"        │
└─────────────────────────────────┘
         ↑        ↑        ↑
     [Node1]  [Node2]  [Node3]
```

## 4. 자료구조 관점에서의 Behavior Tree

### 4.1 트리 구조

```python
class Node:
    def __init__(self, name):
        self.name = name
        self.parent = None
        self.children = []  # Composite 노드의 경우
        self.status = Status.INVALID

    def tick(self) -> Status:
        raise NotImplementedError

class Composite(Node):
    def add_child(self, child: Node):
        child.parent = self
        self.children.append(child)

class Sequence(Composite):
    def tick(self) -> Status:
        for child in self.children:
            status = child.tick()
            if status != Status.SUCCESS:
                return status
        return Status.SUCCESS

class Selector(Composite):
    def tick(self) -> Status:
        for child in self.children:
            status = child.tick()
            if status != Status.FAILURE:
                return status
        return Status.FAILURE
```

### 4.2 시간 복잡도

| 연산 | 복잡도 | 설명 |
|------|--------|------|
| Tick (최선) | O(1) | 첫 번째 노드에서 결정 |
| Tick (최악) | O(n) | 모든 노드 방문 |
| 노드 추가 | O(1) | 리스트 끝에 추가 |
| 노드 검색 | O(n) | 전체 트리 순회 |

## 5. 활용 예시

### 5.1 게임 AI - NPC 경비병

```
Selector [순찰 또는 전투]
├── Sequence [전투 모드]
│   ├── Condition: 적 발견?
│   ├── Action: 경고 발령
│   └── Selector [공격 방법 선택]
│       ├── Sequence [근거리 공격]
│       │   ├── Condition: 사거리 내?
│       │   └── Action: 근접 공격
│       └── Sequence [원거리 공격]
│           ├── Condition: 탄약 있음?
│           └── Action: 사격
└── Sequence [순찰 모드]
    ├── Action: 다음 웨이포인트로 이동
    ├── Action: 주변 탐색
    └── Action: 3초 대기
```

### 5.2 로보틱스 - 물체 집기

```
Sequence [물체 집기]
├── Selector [물체 찾기]
│   ├── Condition: 물체 위치 알고 있음?
│   └── Action: 카메라로 물체 탐색
├── Action: 물체 위치로 팔 이동
├── Action: 그리퍼 열기
├── Action: 물체에 접근
├── Action: 그리퍼 닫기
└── Condition: 물체 잡힘 확인
```

### 5.3 자율주행 - 차선 변경

```
Sequence [안전한 차선 변경]
├── Condition: 차선 변경 필요?
├── Parallel [안전 확인] (policy: SUCCESS_ON_ALL)
│   ├── Condition: 사이드 미러 확인
│   ├── Condition: 후방 카메라 확인
│   └── Condition: 센서 데이터 확인
├── Action: 방향 지시등 켜기
├── Action: 점진적 차선 이동
└── Action: 방향 지시등 끄기
```

## 6. Behavior Tree의 장점

1. **직관적 설계**: 시각적으로 행동 로직을 이해하고 설계 가능
2. **모듈성**: 각 노드가 독립적이어서 테스트와 재사용이 용이
3. **유지보수성**: 특정 행동만 수정하거나 교체 가능
4. **확장성**: 새로운 노드 타입을 쉽게 정의하고 추가 가능
5. **디버깅 용이**: 트리 구조로 문제 지점 파악이 쉬움

## 7. Behavior Tree의 한계

1. **메모리 사용량**: 복잡한 트리는 많은 노드 객체 생성
2. **설계 복잡성**: 매우 복잡한 행동은 트리가 비대해질 수 있음
3. **Learning의 어려움**: 정적 구조로 인해 학습 기반 적응이 어려움
4. **순차적 제한**: 기본적으로 깊이 우선 순회로 병렬 처리에 제약

## 8. 참고 자료

- [Introduction to Behavior Trees](https://www.behaviortree.dev/)
- [py-trees Documentation](https://py-trees.readthedocs.io/)
- Colledanchise, M., & Ögren, P. (2018). *Behavior Trees in Robotics and AI*
- Millington, I., & Funge, J. (2009). *Artificial Intelligence for Games*
