# py-trees 패키지 사용법

## 1. py-trees 소개

**py-trees**는 Python으로 구현된 Behavior Tree 라이브러리입니다. 로보틱스와 AI 시스템에서 널리 사용되며, 특히 ROS(Robot Operating System)와의 통합을 지원합니다.

### 1.1 주요 특징

- 순수 Python 구현
- 풍부한 내장 노드 타입
- Blackboard를 통한 데이터 공유
- 시각화 도구 지원 (GraphViz, ASCII)
- ROS2 통합 패키지 (py_trees_ros)

### 1.2 설치

```bash
# uv 사용
uv add py-trees

# pip 사용
pip install py-trees
```

## 2. 기본 사용법

### 2.1 노드 상태

py-trees에서 모든 노드는 다음 상태 중 하나를 반환합니다:

```python
import py_trees

# 노드 상태
py_trees.common.Status.SUCCESS   # 성공
py_trees.common.Status.FAILURE   # 실패
py_trees.common.Status.RUNNING   # 실행 중
py_trees.common.Status.INVALID   # 초기 상태
```

### 2.2 행동 노드 만들기

가장 기본적인 노드는 `Behaviour` 클래스를 상속하여 만듭니다:

```python
import py_trees

class SayHello(py_trees.behaviour.Behaviour):
    def __init__(self, name: str):
        super().__init__(name)

    def setup(self, **kwargs):
        """트리 설정 시 한 번 호출"""
        self.logger.info(f"{self.name}: setup")

    def initialise(self):
        """노드가 RUNNING 상태로 진입할 때 호출"""
        self.logger.info(f"{self.name}: initialise")

    def update(self) -> py_trees.common.Status:
        """매 tick마다 호출 - 핵심 로직"""
        print("Hello, Behavior Tree!")
        return py_trees.common.Status.SUCCESS

    def terminate(self, new_status: py_trees.common.Status):
        """노드가 SUCCESS/FAILURE로 종료될 때 호출"""
        self.logger.info(f"{self.name}: terminate ({new_status})")
```

### 2.3 커스텀 노드 상세 가이드

`py_trees.behaviour.Behaviour`는 **모든 노드의 기본 클래스**입니다.

#### 클래스 계층 구조

```
py_trees.behaviour.Behaviour  ← 베이스 클래스
    ├── Composite (Sequence, Selector, Parallel)
    ├── Decorator (Inverter, Retry, Timeout 등)
    └── 커스텀 Leaf 노드 (Action, Condition)
```

#### 핵심 메서드와 호출 순서

```
setup()      →  트리 시작 시 1회 (리소스 초기화)
    ↓
initialise() →  노드 실행 시작할 때마다 (상태 리셋)
    ↓
update()     →  매 tick (RUNNING이면 반복) ★ 핵심 로직
    ↓
terminate()  →  SUCCESS/FAILURE로 끝날 때 (정리)
```

#### 메서드별 역할

| 메서드 | 호출 시점 | 용도 | 필수 여부 |
|--------|----------|------|----------|
| `__init__` | 노드 생성 시 | 파라미터 저장, Blackboard 연결 | **필수** |
| `setup` | 트리 시작 전 1회 | DB 연결, 파일 열기, 센서 초기화 | 선택 |
| `initialise` | 노드 실행 시작마다 | 카운터 리셋, 타이머 시작 | 선택 |
| `update` | 매 tick | **핵심 로직** (반드시 Status 반환) | **필수** |
| `terminate` | 노드 종료 시 | 리소스 해제, 로깅 | 선택 |

#### 커스텀 노드 템플릿

```python
import py_trees
from py_trees.common import Status

class MyCustomNode(py_trees.behaviour.Behaviour):
    """커스텀 노드 템플릿"""

    def __init__(self, name: str, my_param: int = 10):
        # 1. 반드시 부모 __init__ 호출 (name만 전달)
        super().__init__(name)

        # 2. 커스텀 파라미터 저장
        self.my_param = my_param
        self.counter = 0  # 내부 상태

    def setup(self, **kwargs):
        """트리 시작 전 1회 호출 - 무거운 초기화"""
        # DB 연결, 파일 열기, 센서 초기화 등
        self.logger.info(f"{self.name}: setup 완료")

    def initialise(self):
        """노드가 RUNNING으로 진입할 때마다 호출"""
        # 매번 실행 시작 시 리셋이 필요한 값들
        self.counter = 0

    def update(self) -> Status:
        """매 tick마다 호출 - 핵심 로직 (필수)"""
        self.counter += 1

        if self.counter >= self.my_param:
            return Status.SUCCESS
        return Status.RUNNING

    def terminate(self, new_status: Status):
        """SUCCESS/FAILURE로 종료될 때 호출"""
        self.logger.info(f"{self.name}: 종료 ({new_status})")
```

#### 실용적인 예제들

**1. 단순 조건 노드**
```python
class IsHealthLow(py_trees.behaviour.Behaviour):
    def __init__(self, name: str, threshold: int = 30):
        super().__init__(name)
        self.threshold = threshold

    def update(self) -> Status:
        health = get_current_health()  # 외부 함수
        return Status.SUCCESS if health < self.threshold else Status.FAILURE
```

**2. 시간이 걸리는 Action 노드**
```python
class MoveToPosition(py_trees.behaviour.Behaviour):
    def __init__(self, name: str, target_x: float, target_y: float):
        super().__init__(name)
        self.target_x = target_x
        self.target_y = target_y

    def initialise(self):
        self.start_time = time.time()

    def update(self) -> Status:
        current_x, current_y = get_current_position()
        distance = calculate_distance(current_x, current_y,
                                       self.target_x, self.target_y)

        if distance < 0.1:
            return Status.SUCCESS  # 도착

        move_towards(self.target_x, self.target_y)
        return Status.RUNNING  # 아직 이동 중

    def terminate(self, new_status: Status):
        if new_status == Status.SUCCESS:
            print(f"목적지 도착: ({self.target_x}, {self.target_y})")
```

**3. Blackboard 사용 노드**
```python
from py_trees.common import Access

class ReadSensor(py_trees.behaviour.Behaviour):
    def __init__(self, name: str, sensor_name: str):
        super().__init__(name)
        self.sensor_name = sensor_name

        # Blackboard 연결 (__init__에서 설정)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(
            key=f"sensors/{sensor_name}",
            access=Access.WRITE
        )

    def update(self) -> Status:
        value = read_sensor(self.sensor_name)
        self.blackboard.set(f"sensors/{self.sensor_name}", value)
        return Status.SUCCESS
```

### 2.4 내장 행동 노드

py-trees는 자주 사용되는 행동들을 미리 제공합니다:

```python
import py_trees

# 항상 성공
success = py_trees.behaviours.Success(name="AlwaysSuccess")

# 항상 실패
failure = py_trees.behaviours.Failure(name="AlwaysFail")

# N번 tick 후 성공
running_then_success = py_trees.behaviours.Running(name="Running")

# 카운터 (N번 실행 후 성공/실패)
counter = py_trees.behaviours.Count(
    name="Counter",
    fail_until=3,      # 3번까지 실패
    running_until=5,   # 5번까지 RUNNING
    success_until=10   # 10번까지 성공, 이후 FAILURE
)

# 상태 설정 가능한 노드
settable = py_trees.behaviours.SetBlackboardVariable(
    name="SetVariable",
    variable_name="my_var",
    variable_value=42
)
```

## 3. Composite 노드

### 3.1 Sequence (순차 실행)

모든 자식이 성공해야 성공:

```python
import py_trees

# 방법 1: 생성자에서 자식 추가
sequence = py_trees.composites.Sequence(
    name="MySequence",
    memory=True,  # RUNNING 상태 기억
    children=[
        py_trees.behaviours.Success(name="Step1"),
        py_trees.behaviours.Success(name="Step2"),
        py_trees.behaviours.Success(name="Step3"),
    ]
)

# 방법 2: add_child로 추가
sequence = py_trees.composites.Sequence(name="MySequence", memory=True)
sequence.add_child(py_trees.behaviours.Success(name="Step1"))
sequence.add_child(py_trees.behaviours.Success(name="Step2"))
```

**memory 옵션:**
- `memory=True`: RUNNING 상태에서 재개 시 마지막 위치부터 계속
- `memory=False`: 매번 처음 자식부터 다시 시작

### 3.2 Selector (선택 실행)

하나라도 성공하면 성공:

```python
selector = py_trees.composites.Selector(
    name="TryOptions",
    memory=False,  # 매번 첫 번째 자식부터 시도
    children=[
        py_trees.behaviours.Failure(name="Option1"),
        py_trees.behaviours.Failure(name="Option2"),
        py_trees.behaviours.Success(name="Option3"),  # 여기서 성공
    ]
)
```

### 3.3 Parallel (병렬 실행)

모든 자식을 동시에 실행:

```python
parallel = py_trees.composites.Parallel(
    name="DoSimultaneously",
    policy=py_trees.common.ParallelPolicy.SuccessOnAll(),
    children=[
        py_trees.behaviours.Success(name="Task1"),
        py_trees.behaviours.Success(name="Task2"),
    ]
)

# 정책 옵션:
# - SuccessOnAll(): 모두 성공해야 성공
# - SuccessOnOne(): 하나라도 성공하면 성공
# - SuccessOnSelected(children): 지정된 자식들이 성공해야 성공
```

## 4. Decorator 노드

자식 노드의 행동을 수정하는 래퍼 노드:

### 4.1 내장 Decorator

```python
import py_trees
from py_trees import decorators

child = py_trees.behaviours.Success(name="Child")

# Inverter: 결과 반전 (SUCCESS ↔ FAILURE)
inverter = decorators.Inverter(name="Not", child=child)

# Succeeder: 항상 SUCCESS 반환
succeeder = decorators.SuccessIsRunning(name="KeepRunning", child=child)

# FailureIsSuccess: FAILURE를 SUCCESS로 변환
failure_ok = decorators.FailureIsSuccess(name="IgnoreFailure", child=child)

# Repeat: N번 반복
repeat = decorators.Repeat(name="Repeat3Times", child=child, num_success=3)

# Retry: 실패 시 N번 재시도
retry = decorators.Retry(name="Retry3Times", child=child, num_failures=3)

# Timeout: 시간 제한
timeout = decorators.Timeout(name="Timeout5s", child=child, duration=5.0)

# OneShot: 한 번만 실행
oneshot = decorators.OneShot(name="OnlyOnce", child=child)
```

### 4.2 커스텀 Decorator 만들기

```python
class DebugDecorator(py_trees.decorators.Decorator):
    def __init__(self, name: str, child: py_trees.behaviour.Behaviour):
        super().__init__(name=name, child=child)

    def update(self) -> py_trees.common.Status:
        # 자식 실행 전 로깅
        print(f"[DEBUG] Before: {self.decorated.name}")

        # 자식 노드 실행
        status = self.decorated.status

        # 자식 실행 후 로깅
        print(f"[DEBUG] After: {self.decorated.name} -> {status}")

        return status
```

## 5. Blackboard (데이터 공유)

### 5.1 Blackboard란?

**노드 간 데이터를 공유하는 중앙 저장소**입니다. 노드들이 직접 서로 참조하지 않고, Blackboard를 통해 간접적으로 통신합니다.

```
┌─────────────────────────────────────┐
│            Blackboard               │
│  ┌─────────────────────────────┐   │
│  │ target_position: (10, 20)    │   │
│  │ enemy_detected: True         │   │
│  │ health: 75                   │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
       ↑ WRITE      ↓ READ
   [SensorNode]  [ActionNode]
```

**왜 Blackboard를 사용하는가?**
- 노드 간 **결합도 감소**: 노드가 서로 직접 참조하지 않음
- **데이터 흐름 명확화**: 누가 데이터를 생산/소비하는지 파악 가능
- **디버깅 용이**: 중앙에서 모든 데이터 상태 확인 가능

### 5.2 READ/WRITE 권한 시스템

#### 왜 권한이 필요한가?

**권한 없이 사용하면 발생하는 문제:**

```python
# 나쁜 예: 아무나 수정 가능
class NodeA:
    def update(self):
        blackboard.health = 100  # 체력 설정

class NodeB:
    def update(self):
        blackboard.health = 50   # 실수로 덮어씀!

class NodeC:
    def update(self):
        blackboard.health = "full"  # 타입도 바꿔버림!
```

**결과**: 누가 언제 값을 바꿨는지 추적 불가, 버그 발생

#### 권한으로 역할 분리

```python
from py_trees.common import Access

# 센서 노드: 데이터 생산자 (WRITE)
class SensorNode(py_trees.behaviour.Behaviour):
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="health", access=Access.WRITE)  # 쓰기 권한

    def update(self):
        self.blackboard.health = read_health_sensor()  # OK
        return Status.SUCCESS

# 행동 노드: 데이터 소비자 (READ)
class ActionNode(py_trees.behaviour.Behaviour):
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="health", access=Access.READ)  # 읽기만

    def update(self):
        if self.blackboard.health < 30:  # OK: 읽기
            return Status.SUCCESS
        # self.blackboard.health = 100  # ERROR! 쓰기 권한 없음
        return Status.FAILURE
```

#### 권한 종류

| 권한 | 설명 | 용도 |
|------|------|------|
| `Access.READ` | 읽기만 가능 | 조건 체크, 의사결정 |
| `Access.WRITE` | 읽기 + 쓰기 | 센서 데이터 저장, 상태 업데이트 |
| `Access.EXCLUSIVE_WRITE` | 배타적 쓰기 (다른 노드 쓰기 금지) | 중요 데이터 보호 |

#### READ 권한의 장점

1. **의도 명확화**: "이 노드는 데이터를 읽기만 한다"
2. **실수 방지**: 실수로 값을 변경하면 에러 발생
3. **디버깅**: 값이 이상하면 WRITE 권한 가진 노드만 확인
4. **문서화**: 코드만 봐도 데이터 흐름 파악 가능

```python
# 코드만 봐도 알 수 있음:
# - SensorNode가 "distance" 값을 생성 (WRITE)
# - CheckDistance가 "distance" 값을 읽어서 판단 (READ)

class SensorNode:
    self.blackboard.register_key(key="distance", access=Access.WRITE)  # 생산자

class CheckDistance:
    self.blackboard.register_key(key="distance", access=Access.READ)   # 소비자
```

### 5.3 실제 데이터 흐름 예시

로봇 시스템에서의 데이터 흐름:

```
[카메라] ──WRITE──> "target_position" ──READ──> [이동 컨트롤러]
[배터리 센서] ──WRITE──> "battery_level" ──READ──> [충전 판단]
[이동 컨트롤러] ──WRITE──> "current_position" ──READ──> [경로 계획]
```

```python
class CameraNode(py_trees.behaviour.Behaviour):
    """카메라: target_position 생산자"""
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="target_position", access=Access.WRITE)

    def update(self):
        self.blackboard.target_position = detect_target()
        return Status.SUCCESS


class MoveController(py_trees.behaviour.Behaviour):
    """이동: target_position 소비자, current_position 생산자"""
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="target_position", access=Access.READ)   # 읽기
        self.blackboard.register_key(key="current_position", access=Access.WRITE)  # 쓰기

    def update(self):
        target = self.blackboard.target_position  # 읽기
        # 이동 로직...
        self.blackboard.current_position = new_pos  # 쓰기
        return Status.RUNNING


class BatteryChecker(py_trees.behaviour.Behaviour):
    """배터리 체크: 읽기만 필요"""
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="battery_level", access=Access.READ)

    def update(self):
        if self.blackboard.battery_level < 20:
            return Status.SUCCESS  # 충전 필요
        return Status.FAILURE
```

### 5.4 기본 사용법

```python
import py_trees

# Blackboard 클라이언트 생성
blackboard = py_trees.blackboard.Client(name="MyClient")

# 변수 등록 및 접근 권한 설정
blackboard.register_key(
    key="target",
    access=py_trees.common.Access.WRITE
)
blackboard.register_key(
    key="health",
    access=py_trees.common.Access.READ
)

# 값 쓰기
blackboard.target = {"x": 10, "y": 20}

# 값 읽기
print(blackboard.target)  # {'x': 10, 'y': 20}
```

### 5.5 내장 Blackboard 노드

```python
# 값 설정 노드
set_var = py_trees.behaviours.SetBlackboardVariable(
    name="SetTarget",
    variable_name="target_position",
    variable_value=(100, 200),
    overwrite=True
)

# 값 확인 노드 (조건)
check_var = py_trees.behaviours.CheckBlackboardVariableExists(
    name="HasTarget",
    variable_name="target_position"
)

# 값 비교 노드
compare = py_trees.behaviours.CheckBlackboardVariableValue(
    name="IsHealthLow",
    check=py_trees.common.ComparisonExpression(
        variable="health",
        value=20,
        operator=py_trees.common.Comparison.LESS_THAN
    )
)
```

### 5.6 요약: 생산자/소비자 패턴

| 역할 | 권한 | 예시 노드 |
|------|------|----------|
| **생산자** | WRITE | 센서, 카메라, 계산 노드 |
| **소비자** | READ | 조건 체크, 의사결정, 행동 노드 |
| **양방향** | WRITE (읽기 포함) | 상태 업데이트 노드 |

## 6. 우선순위와 동적 선택

### 6.1 기본 Selector = 암묵적 우선순위

Selector의 **자식 순서 자체가 우선순위**입니다. 앞에 있는 자식이 먼저 시도됩니다:

```python
selector = py_trees.composites.Selector(
    name="PrioritySelect",
    memory=False,
    children=[
        emergency_handler,   # 1순위: 긴급 상황 (먼저 시도)
        main_task,           # 2순위: 주요 작업
        fallback_action,     # 3순위: 최후 수단
    ]
)
```

### 6.2 조건 기반 우선순위

조건 노드를 사용해 상황에 따라 다른 행동을 선택:

```python
root = py_trees.composites.Selector(
    name="SmartSelect",
    memory=False,
    children=[
        # 최적 시나리오: 점수 90 이상
        py_trees.composites.Sequence(name="BestOption", children=[
            CheckScore("IsScoreHigh", threshold=90),
            DoOptimalAction(),
        ]),
        # 괜찮은 시나리오: 점수 60 이상
        py_trees.composites.Sequence(name="GoodOption", children=[
            CheckScore("IsScoreOk", threshold=60),
            DoGoodAction(),
        ]),
        # 기본 행동
        DoFallbackAction(),
    ]
)
```

### 6.3 유틸리티 기반 선택 (Utility-based Selection)

동적으로 "최적의" 옵션을 선택하려면 커스텀 Selector를 구현합니다:

```python
from py_trees.common import Status

class UtilitySelector(py_trees.composites.Composite):
    """유틸리티 점수가 가장 높은 자식을 실행"""

    def __init__(self, name: str, memory: bool = False):
        super().__init__(name=name, children=[])
        self.memory = memory

    def tick(self):
        # 1. 각 자식의 유틸리티 점수 계산
        scored = []
        for child in self.children:
            score = self._get_utility(child)
            scored.append((score, child))

        # 2. 점수 높은 순 정렬
        scored.sort(key=lambda x: x[0], reverse=True)

        # 3. 가장 높은 점수의 자식부터 실행
        for score, child in scored:
            child.tick_once()
            if child.status != Status.FAILURE:
                self.status = child.status
                return self.status

        self.status = Status.FAILURE
        return self.status

    def _get_utility(self, child) -> float:
        """자식의 유틸리티 점수 반환"""
        if hasattr(child, 'calculate_utility'):
            return child.calculate_utility()
        return getattr(child, 'utility_score', 0)


# 점수를 가진 행동 노드
class ScoredBehaviour(py_trees.behaviour.Behaviour):
    def __init__(self, name: str, base_score: float = 1.0):
        super().__init__(name)
        self.base_score = base_score

    def calculate_utility(self) -> float:
        """현재 상황에서의 점수 (오버라이드해서 사용)"""
        return self.base_score


# 예시: 상황에 따라 점수가 변하는 공격 행동
class AttackBehaviour(ScoredBehaviour):
    def calculate_utility(self) -> float:
        distance = get_enemy_distance()
        health = get_my_health()

        if distance < 2 and health > 50:
            return 100  # 근접 + 체력 충분 → 최우선
        elif distance < 5:
            return 50
        return 10

    def update(self) -> Status:
        # 공격 로직
        return Status.SUCCESS
```

### 6.4 Blackboard를 활용한 동적 우선순위

```python
class DynamicPrioritySelector(py_trees.composites.Selector):
    """Blackboard의 우선순위 정보를 참조하는 Selector"""

    def __init__(self, name: str):
        super().__init__(name=name, memory=False)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="priorities", access=Access.READ)

    def tick(self):
        # Blackboard에서 우선순위 읽기
        try:
            priorities = self.blackboard.priorities  # {"Attack": 100, "Flee": 80}
        except KeyError:
            priorities = {}

        # 우선순위에 따라 자식 정렬
        def get_priority(child):
            return priorities.get(child.name, 0)

        sorted_children = sorted(self.children, key=get_priority, reverse=True)

        # 정렬된 순서로 실행
        for child in sorted_children:
            child.tick_once()
            if child.status != Status.FAILURE:
                self.status = child.status
                return self.status

        self.status = Status.FAILURE
        return self.status
```

### 6.5 사용 시나리오 비교

| 방법 | 사용 시점 | 복잡도 |
|------|----------|--------|
| **순서 기반** | 우선순위가 고정된 경우 | 낮음 |
| **조건 기반** | 몇 가지 명확한 조건이 있는 경우 | 중간 |
| **유틸리티 기반** | 여러 요소를 종합해 최적 선택이 필요한 경우 | 높음 |

## 7. 트리 실행

### 6.1 단순 실행

```python
import py_trees

# 트리 구성
root = py_trees.composites.Sequence(
    name="Root",
    memory=True,
    children=[
        py_trees.behaviours.Success(name="Step1"),
        py_trees.behaviours.Success(name="Step2"),
    ]
)

# setup 호출 (필수)
root.setup_with_descendants()

# 한 번 tick
root.tick_once()
print(f"Status: {root.status}")
```

### 6.2 BehaviourTree 클래스 사용

```python
import py_trees

# 트리 구성
root = py_trees.composites.Selector(name="Root", memory=False)
# ... 자식 노드 추가 ...

# BehaviourTree 래퍼 사용
tree = py_trees.trees.BehaviourTree(root=root)

# setup
tree.setup(timeout=15)

# 반복 실행
for i in range(10):
    tree.tick()
    print(f"Tick {i}: {tree.root.status}")

# 종료
tree.shutdown()
```

### 6.3 주기적 실행

```python
import py_trees
import time

tree = py_trees.trees.BehaviourTree(root=root)
tree.setup(timeout=15)

# tick_tock 사용 (내부 타이머)
tree.tick_tock(
    period_ms=100,      # 100ms 주기
    number_of_iterations=50  # 50번 반복
)

# 또는 수동 루프
try:
    while True:
        tree.tick()
        time.sleep(0.1)  # 100ms 대기
except KeyboardInterrupt:
    tree.shutdown()
```

## 8. 시각화

### 7.1 ASCII 출력

```python
import py_trees

root = py_trees.composites.Sequence(
    name="Root",
    memory=True,
    children=[
        py_trees.behaviours.Success(name="Action1"),
        py_trees.composites.Selector(
            name="Choices",
            memory=False,
            children=[
                py_trees.behaviours.Failure(name="Try1"),
                py_trees.behaviours.Success(name="Try2"),
            ]
        ),
    ]
)

# ASCII 트리 출력
print(py_trees.display.ascii_tree(root))
```

출력:
```
[-] Root
    --> Action1
    (-) Choices
        --> Try1
        --> Try2
```

### 7.2 GraphViz 출력

```python
import py_trees

# DOT 형식으로 내보내기
py_trees.display.render_dot_tree(root, name="my_tree")
# my_tree.dot, my_tree.png, my_tree.svg 파일 생성
```

### 7.3 실행 중 상태 출력

```python
import py_trees

# 트리 상태를 유니코드로 출력
tree = py_trees.trees.BehaviourTree(root=root)

def print_tree(tree):
    print(py_trees.display.unicode_tree(
        root=tree.root,
        show_status=True
    ))

# visitor를 사용한 콜백
tree.visitors.append(
    py_trees.visitors.DebugVisitor()
)

tree.tick()
print_tree(tree)
```

## 9. 고급 기능

### 8.1 Idiom (관용 패턴)

py-trees는 자주 사용되는 패턴을 제공합니다:

```python
import py_trees
from py_trees import idioms

# Oneshot 패턴: 성공할 때까지 한 번만 실행
oneshot_sequence = idioms.oneshot(
    name="DoOnce",
    behaviour=py_trees.behaviours.Success(name="Task"),
    variable_name="task_done"
)

# Pickup 패턴: 조건이 참이면 행동 실행
pick_up_where_left_off = idioms.pick_up_where_you_left_off(
    name="ResumableTask",
    tasks=[
        py_trees.behaviours.Success(name="Phase1"),
        py_trees.behaviours.Success(name="Phase2"),
    ]
)
```

### 8.2 Guard (가드 조건)

조건 체크와 행동을 결합:

```python
# EternalGuard: 조건 실패 시 자식 중단
eternal_guard = py_trees.decorators.EternalGuard(
    name="GuardedAction",
    condition=py_trees.behaviours.CheckBlackboardVariableValue(
        name="IsEnabled",
        check=py_trees.common.ComparisonExpression(
            variable="enabled",
            value=True,
            operator=py_trees.common.Comparison.EQUAL
        )
    ),
    child=py_trees.behaviours.Running(name="LongTask")
)
```

### 8.3 동적 트리 수정

```python
# 런타임에 자식 추가/제거
root = py_trees.composites.Sequence(name="Dynamic", memory=True)

# 자식 추가
new_child = py_trees.behaviours.Success(name="NewTask")
root.add_child(new_child)

# 자식 제거
root.remove_child(new_child)

# 자식 교체
old_child = root.children[0]
root.replace_child(old_child, new_child)

# 특정 위치에 삽입
root.insert_child(new_child, index=0)
```

## 10. 모범 사례

### 9.1 노드 설계 원칙

1. **단일 책임**: 각 노드는 하나의 작업만 수행
2. **상태 무관**: 가능하면 stateless로 설계
3. **빠른 실행**: update()는 블로킹하지 않도록
4. **명확한 이름**: 노드 이름으로 기능 파악 가능하게

### 9.2 트리 구조화

```python
# 좋은 예: 관심사 분리
root = py_trees.composites.Selector(
    name="RobotBehavior",
    children=[
        create_emergency_subtree(),    # 긴급 상황 처리
        create_mission_subtree(),      # 미션 수행
        create_idle_subtree(),         # 대기 행동
    ]
)

# 나쁜 예: 평탄한 구조
root = py_trees.composites.Selector(
    name="FlatRobot",
    children=[
        check_battery_low,
        flee_from_danger,
        attack_enemy,
        collect_item,
        patrol_area,
        idle,
    ]
)
```

### 9.3 Blackboard 사용 가이드

```python
# 좋은 예: 명시적 접근 권한
class MyBehaviour(py_trees.behaviour.Behaviour):
    def __init__(self, name):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name)
        # 명시적으로 필요한 키만 등록
        self.blackboard.register_key(key="sensor_data", access=Access.READ)
        self.blackboard.register_key(key="output", access=Access.WRITE)

# 나쁜 예: 전역 접근
blackboard = py_trees.blackboard.Client()
blackboard.register_key(key="/", access=Access.WRITE)  # 전체 접근 권한
```

## 11. 예제 프로젝트

예제 코드는 `examples/` 디렉토리에서 확인할 수 있습니다:

- `01_basic_tree.py`: 기본 트리 구성과 실행
- `02_blackboard_usage.py`: Blackboard를 활용한 데이터 공유
- `03_robot_behavior.py`: 로봇 행동 시뮬레이션
- `04_game_ai.py`: 게임 NPC AI 예제
- `05_practical_example.py`: **실전 예제** - 동적 트리, 외부 이벤트 처리

## 12. 참고 자료

- [py-trees 공식 문서](https://py-trees.readthedocs.io/)
- [py-trees GitHub](https://github.com/splintered-reality/py_trees)
- [py_trees_ros (ROS2 통합)](https://github.com/splintered-reality/py_trees_ros)
