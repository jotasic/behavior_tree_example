"""
04_game_ai.py - 게임 NPC AI 예제

이 예제에서는 게임에서 사용되는 NPC AI를 구현합니다:
1. 경비병 AI (순찰, 추격, 공격)
2. 데코레이터 활용
3. 서브트리 구성
4. 동적 행동 변경
"""

import random
import time
from dataclasses import dataclass
from enum import Enum

import py_trees
from py_trees.common import Status


# ============================================================
# 게임 세계 시뮬레이션
# ============================================================
class EntityType(Enum):
    GUARD = "guard"
    PLAYER = "player"


@dataclass
class Position:
    x: float
    y: float

    def distance_to(self, other: "Position") -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


@dataclass
class Entity:
    name: str
    type: EntityType
    position: Position
    health: int
    max_health: int
    attack_power: int
    detection_range: float
    attack_range: float


class GameWorld:
    """간단한 게임 세계 시뮬레이션"""

    def __init__(self):
        self.guard = Entity(
            name="경비병",
            type=EntityType.GUARD,
            position=Position(5, 5),
            health=100,
            max_health=100,
            attack_power=10,
            detection_range=8.0,
            attack_range=2.0,
        )

        self.player = Entity(
            name="플레이어",
            type=EntityType.PLAYER,
            position=Position(15, 15),
            health=80,
            max_health=100,
            attack_power=15,
            detection_range=5.0,
            attack_range=1.5,
        )

        self.patrol_points = [
            Position(0, 0),
            Position(10, 0),
            Position(10, 10),
            Position(0, 10),
        ]
        self.current_patrol_index = 0
        self.alert_level = 0  # 0: 평화, 1: 경계, 2: 전투

    def get_distance_to_player(self) -> float:
        return self.guard.position.distance_to(self.player.position)

    def is_player_detected(self) -> bool:
        return self.get_distance_to_player() <= self.guard.detection_range

    def is_player_in_attack_range(self) -> bool:
        return self.get_distance_to_player() <= self.guard.attack_range

    def move_player_randomly(self):
        """플레이어 랜덤 이동 시뮬레이션"""
        dx = random.uniform(-2, 2)
        dy = random.uniform(-2, 2)
        self.player.position.x = max(0, min(20, self.player.position.x + dx))
        self.player.position.y = max(0, min(20, self.player.position.y + dy))


# 전역 게임 월드
world = GameWorld()


# ============================================================
# 조건 노드들
# ============================================================
class IsPlayerDetected(py_trees.behaviour.Behaviour):
    """플레이어가 감지되었는지 확인"""

    def update(self) -> Status:
        detected = world.is_player_detected()
        distance = world.get_distance_to_player()
        print(f"    [조건] 플레이어 감지? 거리: {distance:.1f} -> {'예' if detected else '아니오'}")
        return Status.SUCCESS if detected else Status.FAILURE


class IsPlayerInAttackRange(py_trees.behaviour.Behaviour):
    """플레이어가 공격 범위 내인지 확인"""

    def update(self) -> Status:
        in_range = world.is_player_in_attack_range()
        distance = world.get_distance_to_player()
        print(f"    [조건] 공격 범위? 거리: {distance:.1f} -> {'예' if in_range else '아니오'}")
        return Status.SUCCESS if in_range else Status.FAILURE


class IsHealthLow(py_trees.behaviour.Behaviour):
    """체력이 낮은지 확인"""

    def __init__(self, name: str, threshold: float = 0.3):
        super().__init__(name)
        self.threshold = threshold

    def update(self) -> Status:
        health_ratio = world.guard.health / world.guard.max_health
        is_low = health_ratio < self.threshold
        print(
            f"    [조건] 체력 낮음? {world.guard.health}HP ({health_ratio:.0%}) -> {'예' if is_low else '아니오'}"
        )
        return Status.SUCCESS if is_low else Status.FAILURE


class IsAlertLevelHigh(py_trees.behaviour.Behaviour):
    """경계 수준이 높은지 확인"""

    def __init__(self, name: str, level: int = 1):
        super().__init__(name)
        self.level = level

    def update(self) -> Status:
        is_alert = world.alert_level >= self.level
        print(
            f"    [조건] 경계 수준? {world.alert_level} >= {self.level} -> {'예' if is_alert else '아니오'}"
        )
        return Status.SUCCESS if is_alert else Status.FAILURE


# ============================================================
# 행동 노드들
# ============================================================
class Patrol(py_trees.behaviour.Behaviour):
    """순찰 경로를 따라 이동"""

    def update(self) -> Status:
        target = world.patrol_points[world.current_patrol_index]
        guard_pos = world.guard.position

        # 목표 지점까지 이동
        dx = target.x - guard_pos.x
        dy = target.y - guard_pos.y
        distance = (dx**2 + dy**2) ** 0.5

        if distance < 0.5:
            # 다음 순찰 지점으로
            world.current_patrol_index = (world.current_patrol_index + 1) % len(world.patrol_points)
            print(
                f"    [순찰] 웨이포인트 도착! 다음 목표: {world.patrol_points[world.current_patrol_index]}"
            )
            return Status.SUCCESS

        # 이동
        speed = 1.0
        if distance > 0:
            guard_pos.x += (dx / distance) * speed
            guard_pos.y += (dy / distance) * speed

        print(f"    [순찰] 이동 중... 위치: ({guard_pos.x:.1f}, {guard_pos.y:.1f})")
        return Status.RUNNING


class ChasePlayer(py_trees.behaviour.Behaviour):
    """플레이어 추격"""

    def update(self) -> Status:
        guard_pos = world.guard.position
        player_pos = world.player.position

        dx = player_pos.x - guard_pos.x
        dy = player_pos.y - guard_pos.y
        distance = (dx**2 + dy**2) ** 0.5

        if distance <= world.guard.attack_range:
            print("    [추격] 플레이어에게 도달!")
            return Status.SUCCESS

        # 추격 (순찰보다 빠름)
        speed = 1.5
        if distance > 0:
            guard_pos.x += (dx / distance) * speed
            guard_pos.y += (dy / distance) * speed

        print(f"    [추격] 플레이어 추격 중! 거리: {distance:.1f}")
        return Status.RUNNING


class AttackPlayer(py_trees.behaviour.Behaviour):
    """플레이어 공격"""

    def update(self) -> Status:
        if not world.is_player_in_attack_range():
            print("    [공격] 대상이 범위를 벗어남!")
            return Status.FAILURE

        # 공격
        damage = world.guard.attack_power
        world.player.health = max(0, world.player.health - damage)
        print(f"    [공격] 플레이어 공격! {damage} 데미지, 플레이어 HP: {world.player.health}")

        # 플레이어도 반격 (시뮬레이션)
        if random.random() > 0.3:
            counter_damage = world.player.attack_power // 2
            world.guard.health = max(0, world.guard.health - counter_damage)
            print(
                f"    [공격] 플레이어 반격! {counter_damage} 데미지, 경비병 HP: {world.guard.health}"
            )

        return Status.SUCCESS


class RaiseAlert(py_trees.behaviour.Behaviour):
    """경보 발령"""

    def update(self) -> Status:
        if world.alert_level < 2:
            world.alert_level += 1
        print(f"    [경보] 경보 수준 상승! 현재: {world.alert_level}")
        return Status.SUCCESS


class Retreat(py_trees.behaviour.Behaviour):
    """후퇴"""

    def update(self) -> Status:
        guard_pos = world.guard.position
        player_pos = world.player.position

        # 플레이어 반대 방향으로 이동
        dx = guard_pos.x - player_pos.x
        dy = guard_pos.y - player_pos.y
        distance = (dx**2 + dy**2) ** 0.5

        if distance > world.guard.detection_range:
            print("    [후퇴] 안전 거리 확보!")
            return Status.SUCCESS

        speed = 2.0
        if distance > 0:
            guard_pos.x += (dx / distance) * speed
            guard_pos.y += (dy / distance) * speed
            # 경계 유지
            guard_pos.x = max(0, min(20, guard_pos.x))
            guard_pos.y = max(0, min(20, guard_pos.y))

        print(f"    [후퇴] 후퇴 중! 위치: ({guard_pos.x:.1f}, {guard_pos.y:.1f})")
        return Status.RUNNING


class Heal(py_trees.behaviour.Behaviour):
    """체력 회복"""

    def __init__(self, name: str):
        super().__init__(name)
        self.heal_ticks = 0

    def initialise(self):
        self.heal_ticks = 0

    def update(self) -> Status:
        self.heal_ticks += 1
        world.guard.health = min(world.guard.max_health, world.guard.health + 5)

        if world.guard.health >= world.guard.max_health * 0.7:
            print(f"    [회복] 체력 회복 완료! HP: {world.guard.health}")
            return Status.SUCCESS

        print(f"    [회복] 체력 회복 중... HP: {world.guard.health}")
        return Status.RUNNING


class LookAround(py_trees.behaviour.Behaviour):
    """주변 경계"""

    def __init__(self, name: str):
        super().__init__(name)
        self.look_ticks = 0

    def initialise(self):
        self.look_ticks = 0

    def update(self) -> Status:
        self.look_ticks += 1
        print(f"    [경계] 주변 살피는 중... ({self.look_ticks}/2)")

        if self.look_ticks >= 2:
            return Status.SUCCESS
        return Status.RUNNING


# ============================================================
# Behavior Tree 구성
# ============================================================
def create_guard_ai() -> py_trees.behaviour.Behaviour:
    """
    경비병 AI Behavior Tree

    우선순위:
    1. 체력 낮음 -> 후퇴 & 회복
    2. 플레이어 공격 범위 -> 공격
    3. 플레이어 감지 -> 경보 & 추격
    4. 경계 상태 -> 주변 살피기
    5. 기본 -> 순찰
    """

    # 생존 서브트리: 체력 낮으면 후퇴하고 회복
    survival_subtree = py_trees.composites.Sequence(
        name="Survival",
        memory=True,
        children=[
            IsHealthLow("HealthLow?", threshold=0.3),
            Retreat("Retreat"),
            Heal("Heal"),
        ],
    )

    # 전투 서브트리: 공격 범위면 공격
    combat_subtree = py_trees.composites.Sequence(
        name="Combat",
        memory=False,
        children=[
            IsPlayerInAttackRange("InRange?"),
            AttackPlayer("Attack"),
        ],
    )

    # 추격 서브트리: 플레이어 감지 시 경보 & 추격
    chase_subtree = py_trees.composites.Sequence(
        name="Chase",
        memory=True,
        children=[
            IsPlayerDetected("Detected?"),
            RaiseAlert("Alert"),
            ChasePlayer("Chase"),
        ],
    )

    # 경계 서브트리: 경계 수준이 높으면 주변 살피기
    alert_subtree = py_trees.composites.Sequence(
        name="AlertMode",
        memory=True,
        children=[
            IsAlertLevelHigh("AlertHigh?", level=1),
            LookAround("LookAround"),
        ],
    )

    # 순찰 서브트리 (기본 행동)
    patrol_subtree = Patrol("Patrol")

    # 메인 Selector
    root = py_trees.composites.Selector(
        name="GuardAI",
        memory=False,
        children=[
            survival_subtree,  # 1순위: 생존
            combat_subtree,  # 2순위: 전투
            chase_subtree,  # 3순위: 추격
            alert_subtree,  # 4순위: 경계
            patrol_subtree,  # 5순위: 순찰
        ],
    )

    return root


# ============================================================
# 시뮬레이션 실행
# ============================================================
def run_game_simulation(max_ticks: int = 30):
    """게임 AI 시뮬레이션 실행"""

    print("=" * 70)
    print("게임 경비병 AI 시뮬레이션")
    print("=" * 70)

    # 월드 초기화
    global world
    world = GameWorld()

    # 트리 생성
    root = create_guard_ai()

    # 트리 구조 출력
    print("\n[Behavior Tree 구조]")
    print(py_trees.display.ascii_tree(root))

    # 초기 상태
    print("\n[초기 상태]")
    print(
        f"  경비병: 위치=({world.guard.position.x}, {world.guard.position.y}), HP={world.guard.health}"
    )
    print(
        f"  플레이어: 위치=({world.player.position.x}, {world.player.position.y}), HP={world.player.health}"
    )

    # 트리 설정
    root.setup_with_descendants()

    # 시뮬레이션 실행
    print("\n[시뮬레이션 시작]")
    print("-" * 70)

    for tick in range(max_ticks):
        print(f"\n=== Tick {tick + 1} ===")

        # 플레이어 랜덤 이동
        world.move_player_randomly()

        # 상태 출력
        guard_pos = world.guard.position
        player_pos = world.player.position
        distance = world.get_distance_to_player()

        print(f"  [상태] 경비병: ({guard_pos.x:.1f}, {guard_pos.y:.1f}) HP={world.guard.health}")
        print(
            f"  [상태] 플레이어: ({player_pos.x:.1f}, {player_pos.y:.1f}) HP={world.player.health}"
        )
        print(f"  [상태] 거리: {distance:.1f}, 경계수준: {world.alert_level}")

        # 트리 실행
        root.tick_once()

        # 결과 출력
        print(f"  [결과] {root.status.name}")

        # 종료 조건
        if world.player.health <= 0:
            print("\n[게임 종료] 플레이어 처치!")
            break

        if world.guard.health <= 0:
            print("\n[게임 종료] 경비병 사망!")
            break

        time.sleep(0.1)

    # 최종 상태
    print("\n" + "-" * 70)
    print("[최종 상태]")
    print(f"  경비병: HP={world.guard.health}")
    print(f"  플레이어: HP={world.player.health}")
    print(f"  경계 수준: {world.alert_level}")


# ============================================================
# 메인 실행
# ============================================================
def main():
    run_game_simulation(max_ticks=40)


if __name__ == "__main__":
    main()
