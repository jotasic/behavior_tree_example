"""
03_robot_behavior.py - 로봇 행동 시뮬레이션

이 예제에서는 실제 로보틱스 시나리오를 시뮬레이션합니다:
1. 로봇 청소기 AI
2. 배터리 관리 및 충전
3. 장애물 회피
4. 영역 순찰
"""

import random
import time

import py_trees
from py_trees.common import Status


# ============================================================
# 로봇 시뮬레이션 클래스
# ============================================================
class RobotSimulator:
    """로봇 상태를 시뮬레이션하는 클래스"""

    def __init__(self):
        self.battery = 100
        self.position = {"x": 0, "y": 0}
        self.is_charging = False
        self.dirt_map = self._generate_dirt_map()
        self.cleaned_cells = set()

    def _generate_dirt_map(self):
        """먼지가 있는 셀 생성"""
        return {(x, y) for x in range(5) for y in range(5) if random.random() > 0.5}

    def get_battery_level(self):
        return self.battery

    def consume_battery(self, amount=1):
        self.battery = max(0, self.battery - amount)

    def charge_battery(self, amount=10):
        self.battery = min(100, self.battery + amount)

    def is_at_dock(self):
        return self.position == {"x": 0, "y": 0}

    def has_dirt_at_position(self):
        pos = (self.position["x"], self.position["y"])
        return pos in self.dirt_map and pos not in self.cleaned_cells

    def clean_current_position(self):
        pos = (self.position["x"], self.position["y"])
        self.cleaned_cells.add(pos)

    def all_cleaned(self):
        return self.dirt_map.issubset(self.cleaned_cells)


# 전역 로봇 인스턴스
robot = RobotSimulator()


# ============================================================
# 조건 노드들
# ============================================================
class IsBatteryLow(py_trees.behaviour.Behaviour):
    """배터리가 낮은지 확인"""

    def __init__(self, name: str, threshold: int = 20):
        super().__init__(name)
        self.threshold = threshold

    def update(self) -> Status:
        battery = robot.get_battery_level()
        is_low = battery < self.threshold
        status = Status.SUCCESS if is_low else Status.FAILURE
        print(f"    [Check] 배터리 레벨: {battery}% (임계값: {self.threshold}%) -> {status.name}")
        return status


class IsBatteryFull(py_trees.behaviour.Behaviour):
    """배터리가 가득 찼는지 확인"""

    def __init__(self, name: str, threshold: int = 90):
        super().__init__(name)
        self.threshold = threshold

    def update(self) -> Status:
        battery = robot.get_battery_level()
        is_full = battery >= self.threshold
        status = Status.SUCCESS if is_full else Status.FAILURE
        print(
            f"    [Check] 배터리 충전 상태: {battery}% (목표: {self.threshold}%) -> {status.name}"
        )
        return status


class IsAtChargingDock(py_trees.behaviour.Behaviour):
    """충전 독에 있는지 확인"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        at_dock = robot.is_at_dock()
        status = Status.SUCCESS if at_dock else Status.FAILURE
        print(f"    [Check] 충전 독 위치: {at_dock} -> {status.name}")
        return status


class IsDirtyHere(py_trees.behaviour.Behaviour):
    """현재 위치에 먼지가 있는지 확인"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        dirty = robot.has_dirt_at_position()
        status = Status.SUCCESS if dirty else Status.FAILURE
        print(f"    [Check] 현재 위치 먼지: {dirty} -> {status.name}")
        return status


class IsCleaningComplete(py_trees.behaviour.Behaviour):
    """청소가 완료되었는지 확인"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        complete = robot.all_cleaned()
        status = Status.SUCCESS if complete else Status.FAILURE
        print(f"    [Check] 청소 완료: {complete} -> {status.name}")
        return status


# ============================================================
# 행동 노드들
# ============================================================
class GoToChargingDock(py_trees.behaviour.Behaviour):
    """충전 독으로 이동"""

    def __init__(self, name: str):
        super().__init__(name)
        self.ticks = 0

    def initialise(self):
        self.ticks = 0

    def update(self) -> Status:
        self.ticks += 1
        robot.consume_battery(2)

        if robot.is_at_dock():
            print("    [Action] 충전 독 도착!")
            return Status.SUCCESS

        # 원점으로 이동 시뮬레이션
        if robot.position["x"] > 0:
            robot.position["x"] -= 1
        elif robot.position["y"] > 0:
            robot.position["y"] -= 1

        print(f"    [Action] 충전 독으로 이동 중... 위치: {robot.position}")
        return Status.RUNNING


class Charge(py_trees.behaviour.Behaviour):
    """배터리 충전"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        if robot.get_battery_level() >= 90:
            print(f"    [Action] 충전 완료! 배터리: {robot.get_battery_level()}%")
            return Status.SUCCESS

        robot.charge_battery(15)
        print(f"    [Action] 충전 중... 배터리: {robot.get_battery_level()}%")
        return Status.RUNNING


class Clean(py_trees.behaviour.Behaviour):
    """현재 위치 청소"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        robot.clean_current_position()
        robot.consume_battery(3)
        print(
            f"    [Action] 청소 완료! 위치: {robot.position}, 배터리: {robot.get_battery_level()}%"
        )
        return Status.SUCCESS


class MoveToNextCell(py_trees.behaviour.Behaviour):
    """다음 셀로 이동"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        robot.consume_battery(1)

        # 간단한 순찰 패턴: 지그재그로 이동
        if robot.position["x"] < 4:
            robot.position["x"] += 1
        elif robot.position["y"] < 4:
            robot.position["y"] += 1
            robot.position["x"] = 0
        else:
            # 모든 영역 순회 완료, 시작점으로
            robot.position = {"x": 0, "y": 0}

        print(f"    [Action] 이동! 새 위치: {robot.position}, 배터리: {robot.get_battery_level()}%")
        return Status.SUCCESS


class Idle(py_trees.behaviour.Behaviour):
    """대기 상태"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> Status:
        print("    [Action] 대기 중... (모든 작업 완료)")
        return Status.SUCCESS


# ============================================================
# Behavior Tree 구성
# ============================================================
def create_robot_vacuum_tree() -> py_trees.behaviour.Behaviour:
    """
    로봇 청소기 Behavior Tree 구성

    우선순위:
    1. 배터리 부족 -> 충전
    2. 청소 완료 -> 대기
    3. 먼지 발견 -> 청소
    4. 기본 -> 다음 셀로 이동
    """

    # 충전 시퀀스: 배터리 부족 -> 독으로 이동 -> 충전
    charging_sequence = py_trees.composites.Sequence(
        name="ChargingSequence",
        memory=True,
        children=[
            IsBatteryLow("IsBatteryLow", threshold=30),
            py_trees.composites.Selector(
                name="GoToDockOrCharge",
                memory=True,
                children=[
                    py_trees.composites.Sequence(
                        name="AlreadyAtDock",
                        memory=True,
                        children=[
                            IsAtChargingDock("AtDock?"),
                            Charge("Charging"),
                        ],
                    ),
                    py_trees.composites.Sequence(
                        name="NeedToGoDock",
                        memory=True,
                        children=[
                            GoToChargingDock("GoToDock"),
                            Charge("Charging"),
                        ],
                    ),
                ],
            ),
        ],
    )

    # 청소 완료 확인
    idle_sequence = py_trees.composites.Sequence(
        name="IdleWhenComplete",
        memory=False,
        children=[
            IsCleaningComplete("AllClean?"),
            Idle("Idle"),
        ],
    )

    # 청소 시퀀스: 먼지 있으면 청소
    cleaning_sequence = py_trees.composites.Sequence(
        name="CleaningSequence",
        memory=False,
        children=[
            IsDirtyHere("IsDirty?"),
            Clean("Clean"),
        ],
    )

    # 메인 Selector: 우선순위에 따라 행동 선택
    root = py_trees.composites.Selector(
        name="RobotVacuum",
        memory=False,
        children=[
            charging_sequence,  # 1순위: 충전 필요
            idle_sequence,  # 2순위: 청소 완료
            cleaning_sequence,  # 3순위: 현재 위치 청소
            MoveToNextCell("Patrol"),  # 4순위: 다음 셀로 이동
        ],
    )

    return root


# ============================================================
# 시뮬레이션 실행
# ============================================================
def run_simulation(max_ticks: int = 30):
    """로봇 청소기 시뮬레이션 실행"""

    print("=" * 70)
    print("로봇 청소기 Behavior Tree 시뮬레이션")
    print("=" * 70)

    # 로봇 초기화
    global robot
    robot = RobotSimulator()
    robot.battery = 50  # 시작 배터리 50%

    # 트리 생성
    root = create_robot_vacuum_tree()

    # 트리 구조 출력
    print("\n[Behavior Tree 구조]")
    print(py_trees.display.ascii_tree(root))

    print("\n[초기 상태]")
    print(f"  배터리: {robot.battery}%")
    print(f"  위치: {robot.position}")
    print(f"  먼지 위치: {robot.dirt_map}")

    # 트리 설정
    root.setup_with_descendants()

    # 시뮬레이션 실행
    print("\n[시뮬레이션 시작]")
    print("-" * 70)

    for tick in range(max_ticks):
        print(f"\n=== Tick {tick + 1} ===")
        print(f"  상태: 위치={robot.position}, 배터리={robot.battery}%")

        # 트리 실행
        root.tick_once()

        # 결과 출력
        print(f"  트리 결과: {root.status.name}")

        # 종료 조건 확인
        if robot.all_cleaned() and robot.battery > 30:
            print("\n[시뮬레이션 종료] 모든 청소 완료!")
            break

        if robot.battery <= 0:
            print("\n[시뮬레이션 종료] 배터리 소진!")
            break

        time.sleep(0.1)  # 시각적 효과를 위한 짧은 대기

    # 최종 상태
    print("\n" + "-" * 70)
    print("[최종 상태]")
    print(f"  배터리: {robot.battery}%")
    print(f"  위치: {robot.position}")
    print(f"  청소된 셀: {len(robot.cleaned_cells)}/{len(robot.dirt_map)}")


# ============================================================
# 메인 실행
# ============================================================
def main():
    run_simulation(max_ticks=50)


if __name__ == "__main__":
    main()
