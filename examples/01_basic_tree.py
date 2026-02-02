"""
01_basic_tree.py - Behavior Tree 기본 사용법

이 예제에서는 py-trees의 기본적인 사용법을 학습합니다:
1. 커스텀 행동 노드 만들기
2. Composite 노드 (Sequence, Selector) 사용하기
3. 트리 실행 및 시각화
"""

import py_trees


# ============================================================
# 1. 커스텀 행동 노드 정의
# ============================================================
class PrintMessage(py_trees.behaviour.Behaviour):
    """메시지를 출력하는 간단한 행동 노드"""

    def __init__(self, name: str, message: str):
        super().__init__(name)
        self.message = message

    def update(self) -> py_trees.common.Status:
        print(f"  [Action] {self.message}")
        return py_trees.common.Status.SUCCESS


class CheckCondition(py_trees.behaviour.Behaviour):
    """조건을 검사하는 노드"""

    def __init__(self, name: str, condition: bool):
        super().__init__(name)
        self.condition = condition

    def update(self) -> py_trees.common.Status:
        if self.condition:
            print(f"  [Condition] {self.name}: TRUE")
            return py_trees.common.Status.SUCCESS
        else:
            print(f"  [Condition] {self.name}: FALSE")
            return py_trees.common.Status.FAILURE


class Counter(py_trees.behaviour.Behaviour):
    """카운터 노드 - N번 RUNNING 후 SUCCESS"""

    def __init__(self, name: str, count_to: int):
        super().__init__(name)
        self.count_to = count_to
        self.count = 0

    def initialise(self):
        """노드가 처음 실행될 때 초기화"""
        self.count = 0

    def update(self) -> py_trees.common.Status:
        self.count += 1
        print(f"  [Counter] {self.name}: {self.count}/{self.count_to}")

        if self.count >= self.count_to:
            return py_trees.common.Status.SUCCESS
        return py_trees.common.Status.RUNNING


# ============================================================
# 2. 기본 예제: Sequence 노드
# ============================================================
def example_sequence():
    """Sequence 노드 예제

    Sequence는 모든 자식이 SUCCESS를 반환해야 SUCCESS를 반환합니다.
    하나라도 FAILURE를 반환하면 즉시 FAILURE를 반환합니다.
    """
    print("\n" + "=" * 60)
    print("예제 1: Sequence 노드")
    print("=" * 60)

    # Sequence 트리 구성
    root = py_trees.composites.Sequence(
        name="MorningRoutine",
        memory=True,
        children=[
            PrintMessage("WakeUp", "일어나기"),
            PrintMessage("Shower", "샤워하기"),
            PrintMessage("Breakfast", "아침 식사"),
            PrintMessage("GoToWork", "출근하기"),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 트리 실행
    print("\n[실행 결과]")
    root.setup_with_descendants()
    root.tick_once()
    print(f"\n최종 상태: {root.status}")


# ============================================================
# 3. 기본 예제: Selector 노드
# ============================================================
def example_selector():
    """Selector 노드 예제

    Selector는 자식 중 하나가 SUCCESS를 반환하면 SUCCESS를 반환합니다.
    모든 자식이 FAILURE를 반환해야 FAILURE를 반환합니다.
    """
    print("\n" + "=" * 60)
    print("예제 2: Selector 노드")
    print("=" * 60)

    # Selector 트리 구성
    root = py_trees.composites.Selector(
        name="FindFood",
        memory=False,
        children=[
            py_trees.composites.Sequence(
                name="TryRestaurant",
                memory=True,
                children=[
                    CheckCondition("IsRestaurantOpen", condition=False),
                    PrintMessage("EatAtRestaurant", "레스토랑에서 식사"),
                ],
            ),
            py_trees.composites.Sequence(
                name="TryCafe",
                memory=True,
                children=[
                    CheckCondition("IsCafeOpen", condition=False),
                    PrintMessage("EatAtCafe", "카페에서 식사"),
                ],
            ),
            py_trees.composites.Sequence(
                name="CookAtHome",
                memory=True,
                children=[
                    CheckCondition("HaveIngredients", condition=True),
                    PrintMessage("Cook", "집에서 요리하기"),
                ],
            ),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 트리 실행
    print("\n[실행 결과]")
    root.setup_with_descendants()
    root.tick_once()
    print(f"\n최종 상태: {root.status}")


# ============================================================
# 4. RUNNING 상태 예제
# ============================================================
def example_running_state():
    """RUNNING 상태와 memory 옵션 예제

    RUNNING 상태는 작업이 아직 진행 중임을 나타냅니다.
    memory=True일 때 Sequence는 마지막으로 RUNNING을 반환한 자식부터 재개합니다.
    """
    print("\n" + "=" * 60)
    print("예제 3: RUNNING 상태 (memory=True)")
    print("=" * 60)

    # 트리 구성
    root = py_trees.composites.Sequence(
        name="LongTask",
        memory=True,  # RUNNING 위치 기억
        children=[
            PrintMessage("Start", "작업 시작"),
            Counter("Processing", count_to=3),  # 3번 tick 후 완료
            PrintMessage("End", "작업 완료"),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 여러 번 tick
    print("\n[실행 결과 - 여러 번 tick]")
    root.setup_with_descendants()

    for i in range(5):
        print(f"\n--- Tick {i + 1} ---")
        root.tick_once()
        print(f"상태: {root.status}")

        if root.status == py_trees.common.Status.SUCCESS:
            break


# ============================================================
# 5. 복합 트리 예제
# ============================================================
def example_complex_tree():
    """복합 트리 예제

    실제 시나리오: 로봇이 물건을 집어서 목적지로 운반
    """
    print("\n" + "=" * 60)
    print("예제 4: 복합 트리 (로봇 물건 운반)")
    print("=" * 60)

    # 트리 구성
    root = py_trees.composites.Sequence(
        name="TransportObject",
        memory=True,
        children=[
            # 1. 물건 찾기
            py_trees.composites.Selector(
                name="FindObject",
                memory=False,
                children=[
                    CheckCondition("ObjectVisible", condition=True),
                    PrintMessage("SearchObject", "물건 탐색 중..."),
                ],
            ),
            # 2. 물건에 접근
            PrintMessage("ApproachObject", "물건에 접근"),
            # 3. 물건 집기
            py_trees.composites.Sequence(
                name="PickUp",
                memory=True,
                children=[
                    PrintMessage("OpenGripper", "그리퍼 열기"),
                    PrintMessage("Grasp", "물건 잡기"),
                    PrintMessage("CloseGripper", "그리퍼 닫기"),
                ],
            ),
            # 4. 목적지로 이동
            PrintMessage("MoveToDestination", "목적지로 이동"),
            # 5. 물건 내려놓기
            py_trees.composites.Sequence(
                name="PutDown",
                memory=True,
                children=[
                    PrintMessage("OpenGripper2", "그리퍼 열기"),
                    PrintMessage("Release", "물건 놓기"),
                ],
            ),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 트리 실행
    print("\n[실행 결과]")
    root.setup_with_descendants()
    root.tick_once()
    print(f"\n최종 상태: {root.status}")


# ============================================================
# 메인 실행
# ============================================================
def main():
    print("=" * 60)
    print("py-trees 기본 사용법 예제")
    print("=" * 60)

    example_sequence()
    example_selector()
    example_running_state()
    example_complex_tree()

    print("\n" + "=" * 60)
    print("모든 예제 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
