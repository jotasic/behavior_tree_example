# Behavior Tree vs Finite State Machine

## 1. Finite State Machine (FSM) 개요

### 1.1 FSM이란?

**Finite State Machine (유한 상태 기계)**는 유한한 수의 상태(State)와 상태 간의 전이(Transition)로 구성된 수학적 모델입니다. 시스템은 한 번에 하나의 상태에만 있을 수 있으며, 특정 조건(이벤트)에 의해 다른 상태로 전이됩니다.

```
┌─────────┐    적 발견     ┌─────────┐
│  순찰   │ ───────────→  │  전투   │
│ (Patrol)│               │(Combat) │
└─────────┘               └─────────┘
     ↑                         │
     │      적 처치/도망        │
     └─────────────────────────┘
```

### 1.2 FSM의 구성 요소

| 구성 요소 | 설명 | 예시 |
|-----------|------|------|
| **State (상태)** | 시스템이 있을 수 있는 조건 | 대기, 순찰, 전투, 도망 |
| **Transition (전이)** | 상태 간의 이동 | 순찰 → 전투 |
| **Event (이벤트)** | 전이를 유발하는 조건 | 적 발견, 체력 부족 |
| **Action (행동)** | 상태 진입/유지/탈출 시 수행 | 무기 장착, 이동 |

### 1.3 FSM 구현 예시

```python
class State:
    IDLE = "idle"
    PATROL = "patrol"
    CHASE = "chase"
    ATTACK = "attack"
    FLEE = "flee"

class EnemyFSM:
    def __init__(self):
        self.state = State.IDLE

    def update(self, context):
        if self.state == State.IDLE:
            if context.time_to_patrol():
                self.state = State.PATROL

        elif self.state == State.PATROL:
            if context.enemy_detected():
                self.state = State.CHASE

        elif self.state == State.CHASE:
            if context.in_attack_range():
                self.state = State.ATTACK
            elif context.lost_target():
                self.state = State.PATROL

        elif self.state == State.ATTACK:
            if context.health_low():
                self.state = State.FLEE
            elif not context.in_attack_range():
                self.state = State.CHASE
```

## 2. BT와 FSM의 구조적 차이

### 2.1 제어 흐름

**FSM: 상태 중심 (State-Centric)**
```
[상태 A] ──이벤트1──→ [상태 B]
    │                    │
 이벤트2              이벤트3
    ↓                    ↓
[상태 C] ←──이벤트4── [상태 D]
```
- 명시적인 상태 전이 정의 필요
- 그래프(Network) 구조
- 현재 상태가 다음 행동을 결정

**BT: 행동 중심 (Behavior-Centric)**
```
       [Root]
          │
    [Selector]
     /   |   \
  [A]  [B]  [C]
```
- 트리 순회로 행동 결정
- 계층적 트리 구조
- 조건 평가 결과가 행동을 결정

### 2.2 전이 복잡도 비교

**FSM의 전이 폭발 문제 (Transition Explosion)**

상태가 N개일 때, 최악의 경우 전이 수: **O(N²)**

```
5개 상태 FSM의 전이 예시:
┌──────────────────────────────────┐
│         상태 전이 매트릭스         │
├─────┬─────┬─────┬─────┬─────┬────┤
│     │ 대기 │ 순찰 │ 추격 │ 공격 │ 도망│
├─────┼─────┼─────┼─────┼─────┼────┤
│ 대기 │  -  │  ✓  │  ✓  │  -  │  - │
│ 순찰 │  ✓  │  -  │  ✓  │  -  │  ✓ │
│ 추격 │  -  │  ✓  │  -  │  ✓  │  ✓ │
│ 공격 │  -  │  -  │  ✓  │  -  │  ✓ │
│ 도망 │  ✓  │  -  │  -  │  -  │  - │
└─────┴─────┴─────┴─────┴─────┴────┘
가능한 전이: 최대 20개
```

**BT의 해결책**

```
Selector
├── Sequence [도망]
│   ├── Condition: 체력 < 20%
│   └── Action: 도망가기
├── Sequence [공격]
│   ├── Condition: 적 사거리 내
│   └── Action: 공격하기
├── Sequence [추격]
│   ├── Condition: 적 발견
│   └── Action: 추격하기
└── Action: 순찰하기
```
- 전이가 암묵적으로 처리됨
- 우선순위가 트리 구조에 내재됨

## 3. 상세 비교

### 3.1 주요 특성 비교표

| 특성 | FSM | Behavior Tree |
|------|-----|---------------|
| **구조** | 그래프 (방향성 있음) | 트리 (계층적) |
| **상태 관리** | 명시적 상태 | 암묵적 (노드 실행 상태) |
| **전이 정의** | 명시적 (수동 정의) | 암묵적 (트리 구조) |
| **모듈성** | 낮음 (상태 간 강결합) | 높음 (노드 독립적) |
| **재사용성** | 어려움 | 용이 (서브트리 재사용) |
| **확장성** | O(N²) 복잡도 증가 | O(N) 복잡도 증가 |
| **디버깅** | 상태 추적 용이 | 실행 경로 추적 용이 |
| **학습 곡선** | 낮음 | 중간 |
| **반응성** | 이벤트 기반 | tick 기반 |
| **메모리** | 현재 상태만 저장 | 전체 트리 + 상태 저장 |

### 3.2 코드 복잡도 비교

**동일한 행동을 구현할 때:**

```python
# FSM 방식 - 상태 5개, 전이 12개
class GuardFSM:
    def __init__(self):
        self.state = "patrol"
        self.transitions = {
            ("patrol", "enemy_seen"): "alert",
            ("patrol", "tired"): "rest",
            ("alert", "enemy_close"): "attack",
            ("alert", "enemy_lost"): "search",
            ("alert", "tired"): "rest",
            ("attack", "enemy_dead"): "patrol",
            ("attack", "health_low"): "flee",
            ("search", "enemy_found"): "alert",
            ("search", "timeout"): "patrol",
            ("flee", "safe"): "rest",
            ("rest", "rested"): "patrol",
            ("rest", "enemy_seen"): "alert",
        }

    def handle_event(self, event):
        key = (self.state, event)
        if key in self.transitions:
            self.state = self.transitions[key]
```

```python
# BT 방식 - 우선순위 기반 자동 전이
"""
Selector (Guard Behavior)
├── Sequence [Flee]
│   ├── Condition: health < 20%
│   └── Action: flee_to_safety
├── Sequence [Attack]
│   ├── Condition: enemy_in_range
│   └── Action: attack_enemy
├── Sequence [Alert]
│   ├── Condition: enemy_detected
│   └── Selector
│       ├── Action: approach_enemy
│       └── Action: call_backup
├── Sequence [Rest]
│   ├── Condition: stamina < 30%
│   └── Action: rest
└── Action: patrol
"""
```

## 4. Hierarchical FSM (HFSM)

FSM의 복잡도 문제를 해결하기 위한 확장 모델:

### 4.1 HFSM 구조

```
┌────────────────────────────────────┐
│            [Combat]                │
│  ┌─────────┐      ┌─────────┐     │
│  │ Attack  │ ←──→ │ Defend  │     │
│  └─────────┘      └─────────┘     │
└────────────────────────────────────┘
          ↑↓
┌────────────────────────────────────┐
│            [Peaceful]              │
│  ┌─────────┐      ┌─────────┐     │
│  │ Patrol  │ ←──→ │  Rest   │     │
│  └─────────┘      └─────────┘     │
└────────────────────────────────────┘
```

### 4.2 HFSM vs BT

| 측면 | HFSM | BT |
|------|------|-----|
| 복잡도 관리 | 상태 그룹화로 개선 | 트리 구조로 자연스럽게 해결 |
| 상태 전이 | 여전히 명시적 | 암묵적 |
| 구현 복잡도 | 높음 | 중간 |
| 도구 지원 | 제한적 | 풍부함 |

## 5. 언제 무엇을 사용할까?

### 5.1 FSM이 적합한 경우

- **간단한 행동 패턴**: 상태가 5개 이하인 경우
- **명확한 상태 전이**: 전이 조건이 명확하고 적은 경우
- **이벤트 기반 시스템**: 외부 이벤트에 반응하는 시스템
- **UI 상태 관리**: 화면 전환, 다이얼로그 등
- **프로토콜 구현**: 네트워크 프로토콜, 통신 상태

```python
# FSM이 적합한 예: 간단한 문 상태
class DoorFSM:
    states = ["closed", "opening", "open", "closing"]
    #  closed ←→ opening ←→ open ←→ closing ←→ closed
```

### 5.2 BT가 적합한 경우

- **복잡한 AI 행동**: 다양한 조건과 행동의 조합
- **우선순위 기반 의사결정**: 긴급 상황 우선 처리
- **모듈화 필요**: 행동을 재사용하고 조합해야 할 때
- **동적 행동 변경**: 런타임에 행동 구조 수정
- **협업 개발**: 여러 개발자가 행동을 분담 개발

```python
# BT가 적합한 예: 복잡한 NPC AI
"""
게임 캐릭터의 행동:
- 생존 (체력 관리, 도망)
- 전투 (공격, 방어, 스킬 사용)
- 탐험 (이동, 아이템 수집)
- 사회적 상호작용 (대화, 거래)
→ BT로 우선순위와 조합 관리
"""
```

### 5.3 하이브리드 접근법

실제 프로젝트에서는 두 가지를 조합하여 사용:

```
BT (고수준 의사결정)
└── Selector
    ├── Sequence [Combat]
    │   └── FSM (전투 상태 관리)
    │       ├── approach
    │       ├── attack
    │       └── retreat
    └── Sequence [Social]
        └── FSM (대화 상태 관리)
            ├── greeting
            ├── talking
            └── farewell
```

## 6. AI 관점에서의 비교

### 6.1 강화학습과의 통합

**FSM + RL**
- 전이 확률을 학습으로 조정
- Q-값으로 상태 전이 결정
- 제한적: 고정된 상태 구조

**BT + RL**
- 노드 선택 정책 학습
- 서브트리 동적 구성
- 유연함: 새로운 행동 노드 추가 가능

### 6.2 현대 AI 시스템에서의 위치

```
┌─────────────────────────────────────────┐
│         High-Level Planning             │
│    (LLM, Planning Algorithms)           │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│        Behavior Tree / FSM              │
│    (의사결정, 행동 조정)                  │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│         Low-Level Control               │
│    (모터 제어, 경로 계획)                 │
└─────────────────────────────────────────┘
```

## 7. 결론

| 상황 | 권장 |
|------|------|
| 프로토타입/간단한 AI | FSM |
| 복잡한 게임 AI | BT |
| 로봇 행동 제어 | BT |
| UI 상태 관리 | FSM |
| 네트워크 프로토콜 | FSM |
| 자율 에이전트 | BT (+ FSM 하위 노드) |

두 패러다임 모두 각자의 장점이 있으며, 프로젝트 요구사항에 따라 적절히 선택하거나 조합하여 사용하는 것이 바람직합니다.
