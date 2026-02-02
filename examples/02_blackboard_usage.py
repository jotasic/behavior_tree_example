"""
02_blackboard_usage.py - Blackboard를 활용한 데이터 공유

이 예제에서는 Blackboard의 사용법을 학습합니다:
1. Blackboard 기본 사용법
2. 노드 간 데이터 공유
3. 내장 Blackboard 노드 활용
4. 접근 권한 관리
"""

import py_trees
from py_trees.common import Access


# ============================================================
# 1. Blackboard 기본 사용법
# ============================================================
def example_blackboard_basics():
    """Blackboard 기본 사용법"""
    print("\n" + "=" * 60)
    print("예제 1: Blackboard 기본 사용법")
    print("=" * 60)

    # Blackboard 클라이언트 생성
    client = py_trees.blackboard.Client(name="BasicClient")

    # 키 등록 (접근 권한 설정)
    client.register_key(key="robot_name", access=Access.WRITE)
    client.register_key(key="battery_level", access=Access.WRITE)
    client.register_key(key="position", access=Access.WRITE)

    # 값 설정
    client.robot_name = "R2-D2"
    client.battery_level = 85
    client.position = {"x": 10, "y": 20, "z": 0}

    # 값 읽기
    print(f"로봇 이름: {client.robot_name}")
    print(f"배터리 레벨: {client.battery_level}%")
    print(f"위치: {client.position}")

    # Blackboard 전체 내용 출력
    print("\n[Blackboard 내용]")
    print(py_trees.display.unicode_blackboard())


# ============================================================
# 2. 커스텀 노드에서 Blackboard 사용
# ============================================================
class SensorReader(py_trees.behaviour.Behaviour):
    """센서 데이터를 읽어 Blackboard에 저장하는 노드"""

    def __init__(self, name: str):
        super().__init__(name)
        # Blackboard 클라이언트 연결
        self.blackboard = self.attach_blackboard_client(name=name)
        # 쓰기 권한으로 키 등록
        self.blackboard.register_key(key="sensor/distance", access=Access.WRITE)
        self.blackboard.register_key(key="sensor/temperature", access=Access.WRITE)
        self.blackboard.register_key(key="sensor/obstacle_detected", access=Access.WRITE)

    def update(self) -> py_trees.common.Status:
        # 센서 데이터 시뮬레이션
        import random

        distance = random.uniform(0.5, 5.0)
        temperature = random.uniform(20.0, 30.0)
        obstacle = distance < 1.0

        # Blackboard에 저장
        self.blackboard.set("sensor/distance", round(distance, 2))
        self.blackboard.set("sensor/temperature", round(temperature, 1))
        self.blackboard.set("sensor/obstacle_detected", obstacle)

        print(
            f"  [SensorReader] 거리: {distance:.2f}m, 온도: {temperature:.1f}°C, 장애물: {obstacle}"
        )

        return py_trees.common.Status.SUCCESS


class ObstacleChecker(py_trees.behaviour.Behaviour):
    """Blackboard에서 장애물 감지 여부를 확인하는 노드"""

    def __init__(self, name: str):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        # 읽기 권한으로 키 등록
        self.blackboard.register_key(key="sensor/obstacle_detected", access=Access.READ)

    def update(self) -> py_trees.common.Status:
        try:
            obstacle = self.blackboard.sensor.obstacle_detected
            if obstacle:
                print("  [ObstacleChecker] 장애물 감지됨!")
                return py_trees.common.Status.SUCCESS
            else:
                print("  [ObstacleChecker] 장애물 없음")
                return py_trees.common.Status.FAILURE
        except KeyError:
            print("  [ObstacleChecker] 센서 데이터 없음")
            return py_trees.common.Status.FAILURE


class MoveForward(py_trees.behaviour.Behaviour):
    """전진하는 노드"""

    def __init__(self, name: str):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="position/x", access=Access.WRITE)
        self.blackboard.register_key(key="position/x", access=Access.READ)

    def initialise(self):
        # 초기 위치 설정
        if not self.blackboard.exists("position/x"):
            self.blackboard.set("position/x", 0)

    def update(self) -> py_trees.common.Status:
        current_x = self.blackboard.get("position/x")
        new_x = current_x + 1
        self.blackboard.set("position/x", new_x)
        print(f"  [MoveForward] 위치: {current_x} -> {new_x}")
        return py_trees.common.Status.SUCCESS


class StopAndWait(py_trees.behaviour.Behaviour):
    """정지하고 대기하는 노드"""

    def __init__(self, name: str):
        super().__init__(name)

    def update(self) -> py_trees.common.Status:
        print("  [StopAndWait] 정지하고 대기 중...")
        return py_trees.common.Status.SUCCESS


def example_custom_nodes_with_blackboard():
    """커스텀 노드에서 Blackboard 사용 예제"""
    print("\n" + "=" * 60)
    print("예제 2: 커스텀 노드에서 Blackboard 사용")
    print("=" * 60)

    # 트리 구성: 센서 읽기 -> 장애물 있으면 정지, 없으면 전진
    root = py_trees.composites.Sequence(
        name="RobotNavigation",
        memory=True,
        children=[
            SensorReader("ReadSensors"),
            py_trees.composites.Selector(
                name="HandleObstacle",
                memory=False,
                children=[
                    py_trees.composites.Sequence(
                        name="AvoidObstacle",
                        memory=True,
                        children=[
                            ObstacleChecker("CheckObstacle"),
                            StopAndWait("Stop"),
                        ],
                    ),
                    MoveForward("Move"),
                ],
            ),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 여러 번 실행
    print("\n[실행 결과 - 5번 tick]")
    root.setup_with_descendants()

    for i in range(5):
        print(f"\n--- Tick {i + 1} ---")
        root.tick_once()


# ============================================================
# 3. 내장 Blackboard 노드 사용
# ============================================================
def example_builtin_blackboard_nodes():
    """내장 Blackboard 노드 사용 예제"""
    print("\n" + "=" * 60)
    print("예제 3: 내장 Blackboard 노드")
    print("=" * 60)

    # 트리 구성
    root = py_trees.composites.Sequence(
        name="BlackboardOperations",
        memory=True,
        children=[
            # 변수 설정
            py_trees.behaviours.SetBlackboardVariable(
                name="SetHealth",
                variable_name="player/health",
                variable_value=100,
                overwrite=True,
            ),
            py_trees.behaviours.SetBlackboardVariable(
                name="SetMana",
                variable_name="player/mana",
                variable_value=50,
                overwrite=True,
            ),
            # 변수 존재 확인
            py_trees.behaviours.CheckBlackboardVariableExists(
                name="HasHealth",
                variable_name="player/health",
            ),
            # 값 비교
            py_trees.behaviours.CheckBlackboardVariableValue(
                name="IsHealthHigh",
                check=py_trees.common.ComparisonExpression(
                    variable="player/health",
                    value=50,
                    operator=py_trees.common.Comparison.GREATER_THAN,
                ),
            ),
            # 결과 출력
            PrintResult("PrintStatus"),
        ],
    )

    # 트리 시각화
    print("\n[트리 구조]")
    print(py_trees.display.ascii_tree(root))

    # 실행
    print("\n[실행 결과]")
    root.setup_with_descendants()
    root.tick_once()

    # Blackboard 내용 출력
    print("\n[최종 Blackboard 상태]")
    print(py_trees.display.unicode_blackboard())


class PrintResult(py_trees.behaviour.Behaviour):
    """Blackboard 내용을 출력하는 노드"""

    def __init__(self, name: str):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="player/health", access=Access.READ)
        self.blackboard.register_key(key="player/mana", access=Access.READ)

    def update(self) -> py_trees.common.Status:
        health = self.blackboard.get("player/health")
        mana = self.blackboard.get("player/mana")
        print(f"  [PrintResult] Health: {health}, Mana: {mana}")
        return py_trees.common.Status.SUCCESS


# ============================================================
# 4. Blackboard 네임스페이스 활용
# ============================================================
def example_blackboard_namespaces():
    """Blackboard 네임스페이스 활용 예제"""
    print("\n" + "=" * 60)
    print("예제 4: Blackboard 네임스페이스")
    print("=" * 60)

    # 여러 클라이언트가 다른 네임스페이스 사용
    robot1 = py_trees.blackboard.Client(name="Robot1")
    robot1.register_key(key="robot1/position", access=Access.WRITE)
    robot1.register_key(key="robot1/battery", access=Access.WRITE)

    robot2 = py_trees.blackboard.Client(name="Robot2")
    robot2.register_key(key="robot2/position", access=Access.WRITE)
    robot2.register_key(key="robot2/battery", access=Access.WRITE)

    shared = py_trees.blackboard.Client(name="Shared")
    shared.register_key(key="shared/target", access=Access.WRITE)

    # 값 설정
    robot1.set("robot1/position", {"x": 0, "y": 0})
    robot1.set("robot1/battery", 90)

    robot2.set("robot2/position", {"x": 10, "y": 5})
    robot2.set("robot2/battery", 75)

    shared.set("shared/target", {"x": 5, "y": 5})

    # 전체 Blackboard 출력
    print("\n[전체 Blackboard 내용]")
    print(py_trees.display.unicode_blackboard())


# ============================================================
# 메인 실행
# ============================================================
def main():
    print("=" * 60)
    print("py-trees Blackboard 사용법 예제")
    print("=" * 60)

    example_blackboard_basics()
    example_custom_nodes_with_blackboard()
    example_builtin_blackboard_nodes()
    example_blackboard_namespaces()

    print("\n" + "=" * 60)
    print("모든 예제 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
