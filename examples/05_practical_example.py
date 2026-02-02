"""
05_practical_example.py - 실전 예제: 작업 스케줄러 봇

실제 사용 패턴을 반영한 예제:
1. 외부 입력(사용자 명령)에 따른 동적 동작
2. 런타임에 트리 구조 변경
3. 이벤트 기반 상태 변화
4. Blackboard를 통한 외부 시스템 연동
"""

import random
import threading
import time
from dataclasses import dataclass, field
from enum import Enum
from queue import Queue

import py_trees
from py_trees.common import Access, Status


# ============================================================
# 외부 시스템 시뮬레이션
# ============================================================
class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Task:
    """외부에서 들어오는 작업"""

    id: str
    name: str
    priority: TaskPriority
    duration: int  # 완료까지 필요한 tick 수
    progress: int = 0

    def is_complete(self) -> bool:
        return self.progress >= self.duration


@dataclass
class SystemState:
    """외부 시스템 상태 (센서, 이벤트 등)"""

    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    is_emergency: bool = False
    is_paused: bool = False
    incoming_tasks: Queue = field(default_factory=Queue)
    active_tasks: list = field(default_factory=list)
    completed_tasks: list = field(default_factory=list)


# 전역 시스템 상태 (실제로는 외부 API, 센서 등)
system = SystemState()


# ============================================================
# 커스텀 노드들
# ============================================================
class CheckEmergency(py_trees.behaviour.Behaviour):
    """긴급 상황 체크 - 외부 이벤트 감지"""

    def __init__(self, name: str = "CheckEmergency"):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="emergency_handled", access=Access.WRITE)

    def update(self) -> Status:
        if system.is_emergency:
            print("  🚨 [긴급] 긴급 상황 감지!")
            return Status.SUCCESS
        return Status.FAILURE


class HandleEmergency(py_trees.behaviour.Behaviour):
    """긴급 상황 처리"""

    def __init__(self, name: str = "HandleEmergency"):
        super().__init__(name)
        self.handling_ticks = 0

    def initialise(self):
        self.handling_ticks = 0
        print("  🚨 [긴급] 긴급 상황 처리 시작...")

    def update(self) -> Status:
        self.handling_ticks += 1
        print(f"  🚨 [긴급] 처리 중... ({self.handling_ticks}/3)")

        if self.handling_ticks >= 3:
            system.is_emergency = False
            print("  ✅ [긴급] 긴급 상황 해결 완료!")
            return Status.SUCCESS
        return Status.RUNNING


class CheckPaused(py_trees.behaviour.Behaviour):
    """일시정지 상태 체크"""

    def update(self) -> Status:
        if system.is_paused:
            print("  ⏸️  [일시정지] 시스템 일시정지 중...")
            return Status.SUCCESS
        return Status.FAILURE


class CheckNewTasks(py_trees.behaviour.Behaviour):
    """새 작업 확인 및 큐에서 가져오기"""

    def __init__(self, name: str = "CheckNewTasks"):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="pending_task", access=Access.WRITE)

    def update(self) -> Status:
        if not system.incoming_tasks.empty():
            task = system.incoming_tasks.get()
            system.active_tasks.append(task)
            self.blackboard.pending_task = task
            print(f"  📥 [새 작업] '{task.name}' (우선순위: {task.priority.name})")
            return Status.SUCCESS
        return Status.FAILURE


class SelectHighPriorityTask(py_trees.behaviour.Behaviour):
    """가장 높은 우선순위 작업 선택"""

    def __init__(self, name: str = "SelectTask"):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="current_task", access=Access.WRITE)

    def update(self) -> Status:
        if not system.active_tasks:
            return Status.FAILURE

        # 우선순위 높은 순으로 정렬
        system.active_tasks.sort(key=lambda t: t.priority.value, reverse=True)
        task = system.active_tasks[0]
        self.blackboard.current_task = task
        print(f"  🎯 [선택] 작업 선택: '{task.name}'")
        return Status.SUCCESS


class ExecuteTask(py_trees.behaviour.Behaviour):
    """작업 실행"""

    def __init__(self, name: str = "ExecuteTask"):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="current_task", access=Access.READ)

    def update(self) -> Status:
        try:
            task = self.blackboard.current_task
        except KeyError:
            return Status.FAILURE

        task.progress += 1
        progress_pct = (task.progress / task.duration) * 100
        print(f"  ⚙️  [실행] '{task.name}' 진행 중... {progress_pct:.0f}%")

        if task.is_complete():
            system.active_tasks.remove(task)
            system.completed_tasks.append(task)
            print(f"  ✅ [완료] '{task.name}' 완료!")
            return Status.SUCCESS

        return Status.RUNNING


class MonitorResources(py_trees.behaviour.Behaviour):
    """시스템 리소스 모니터링"""

    def __init__(self, name: str = "MonitorResources"):
        super().__init__(name)
        self.blackboard = self.attach_blackboard_client(name=name)
        self.blackboard.register_key(key="resource_warning", access=Access.WRITE)

    def update(self) -> Status:
        # 리소스 시뮬레이션
        system.cpu_usage = random.uniform(20, 90)
        system.memory_usage = random.uniform(30, 80)

        warning = system.cpu_usage > 80 or system.memory_usage > 70
        self.blackboard.resource_warning = warning

        if warning:
            print(f"  ⚠️  [리소스] CPU: {system.cpu_usage:.1f}%, MEM: {system.memory_usage:.1f}%")
        return Status.SUCCESS


class Idle(py_trees.behaviour.Behaviour):
    """대기 상태"""

    def __init__(self, name: str = "Idle"):
        super().__init__(name)

    def update(self) -> Status:
        print("  💤 [대기] 새 작업 대기 중...")
        return Status.SUCCESS


# ============================================================
# 동적 트리 빌더
# ============================================================
class TaskSchedulerTree:
    """
    동적으로 트리를 구성하고 관리하는 클래스

    실전에서는 이런 패턴으로 트리를 관리합니다:
    - 설정에 따라 트리 구조 변경
    - 런타임에 노드 추가/제거
    - 외부 상태에 따른 서브트리 교체
    """

    def __init__(self):
        self.tree = None
        self.root = None
        self._build_tree()

    def _build_tree(self):
        """트리 구성"""
        # 긴급 상황 처리 서브트리
        emergency_subtree = py_trees.composites.Sequence(
            name="EmergencyHandler",
            memory=True,
            children=[
                CheckEmergency(),
                HandleEmergency(),
            ],
        )

        # 일시정지 체크
        pause_check = CheckPaused("PauseCheck")

        # 새 작업 처리 서브트리
        new_task_subtree = py_trees.composites.Sequence(
            name="NewTaskHandler",
            memory=False,
            children=[
                CheckNewTasks(),
            ],
        )

        # 작업 실행 서브트리
        work_subtree = py_trees.composites.Sequence(
            name="WorkHandler",
            memory=True,
            children=[
                SelectHighPriorityTask(),
                ExecuteTask(),
            ],
        )

        # 메인 작업 선택자
        main_selector = py_trees.composites.Selector(
            name="MainSelector",
            memory=False,
            children=[
                emergency_subtree,  # 1순위: 긴급 상황
                pause_check,  # 2순위: 일시정지
                new_task_subtree,  # 3순위: 새 작업 받기
                work_subtree,  # 4순위: 작업 실행
                Idle(),  # 5순위: 대기
            ],
        )

        # 리소스 모니터링과 병렬 실행
        self.root = py_trees.composites.Parallel(
            name="TaskScheduler",
            policy=py_trees.common.ParallelPolicy.SuccessOnAll(),
            children=[
                MonitorResources(),
                main_selector,
            ],
        )

        self.tree = py_trees.trees.BehaviourTree(root=self.root)

    def setup(self):
        """트리 초기화"""
        self.tree.setup(timeout=15)
        print("[시스템] 트리 초기화 완료")

    def tick(self):
        """한 번 실행"""
        self.tree.tick()

    def add_priority_handler(self, priority: TaskPriority):
        """런타임에 우선순위별 핸들러 추가 (동적 트리 수정 예시)"""
        handler = py_trees.behaviours.Success(name=f"Priority{priority.name}Handler")
        # 실제로는 더 복잡한 서브트리를 추가할 수 있음
        self.root.add_child(handler)
        print(f"[시스템] {priority.name} 우선순위 핸들러 추가됨")

    def print_tree(self):
        """트리 구조 출력"""
        print(py_trees.display.ascii_tree(self.root))

    def print_status(self):
        """현재 상태 출력"""
        print(
            py_trees.display.unicode_tree(
                root=self.root,
                show_status=True,
            )
        )

    def shutdown(self):
        """종료"""
        self.tree.shutdown()


# ============================================================
# 외부 이벤트 시뮬레이터
# ============================================================
class EventSimulator:
    """외부 이벤트를 시뮬레이션하는 클래스"""

    def __init__(self):
        self.running = True
        self.task_counter = 0

    def generate_random_task(self):
        """랜덤 작업 생성"""
        self.task_counter += 1
        task = Task(
            id=f"task_{self.task_counter}",
            name=f"작업_{self.task_counter}",
            priority=random.choice(list(TaskPriority)),
            duration=random.randint(2, 5),
        )
        system.incoming_tasks.put(task)
        print(f"\n📨 [이벤트] 새 작업 도착: '{task.name}'")

    def trigger_emergency(self):
        """긴급 상황 발생"""
        system.is_emergency = True
        print("\n🚨 [이벤트] 긴급 상황 발생!")

    def toggle_pause(self):
        """일시정지 토글"""
        system.is_paused = not system.is_paused
        state = "일시정지" if system.is_paused else "재개"
        print(f"\n⏯️  [이벤트] 시스템 {state}")


# ============================================================
# 메인 루프
# ============================================================
def run_scheduler(duration: int = 30):
    """스케줄러 실행"""

    print("=" * 60)
    print("작업 스케줄러 봇 - 실전 예제")
    print("=" * 60)

    # 시스템 초기화
    scheduler = TaskSchedulerTree()
    event_sim = EventSimulator()

    # 트리 구조 출력
    print("\n[Behavior Tree 구조]")
    scheduler.print_tree()

    # 트리 설정
    scheduler.setup()

    # 초기 작업 추가
    print("\n[초기 작업 추가]")
    for _ in range(3):
        event_sim.generate_random_task()
        time.sleep(0.1)

    # 메인 루프
    print("\n[스케줄러 시작]")
    print("-" * 60)

    for tick in range(duration):
        print(f"\n{'=' * 20} Tick {tick + 1} {'=' * 20}")

        # 랜덤 이벤트 발생 시뮬레이션
        rand = random.random()
        if rand < 0.1:  # 10% 확률로 긴급 상황
            event_sim.trigger_emergency()
        elif rand < 0.2:  # 10% 확률로 일시정지 토글
            event_sim.toggle_pause()
        elif rand < 0.35:  # 15% 확률로 새 작업
            event_sim.generate_random_task()

        # 트리 실행
        scheduler.tick()

        # 상태 요약
        print(
            f"\n  [상태] 대기: {len(system.active_tasks)}, "
            f"완료: {len(system.completed_tasks)}, "
            f"긴급: {system.is_emergency}, "
            f"일시정지: {system.is_paused}"
        )

        time.sleep(0.3)

    # 종료
    print("\n" + "-" * 60)
    print("[최종 상태]")
    print(f"  완료된 작업: {len(system.completed_tasks)}")
    print(f"  남은 작업: {len(system.active_tasks)}")

    scheduler.shutdown()


# ============================================================
# 인터랙티브 모드
# ============================================================
def run_interactive():
    """인터랙티브 모드 - 사용자 입력으로 제어"""

    print("=" * 60)
    print("작업 스케줄러 봇 - 인터랙티브 모드")
    print("=" * 60)
    print("\n명령어:")
    print("  t: 새 작업 추가")
    print("  e: 긴급 상황 발생")
    print("  p: 일시정지 토글")
    print("  s: 상태 출력")
    print("  q: 종료")
    print("-" * 60)

    scheduler = TaskSchedulerTree()
    event_sim = EventSimulator()
    scheduler.setup()

    # 입력 스레드
    input_queue = Queue()

    def input_thread():
        while True:
            try:
                cmd = input()
                input_queue.put(cmd)
                if cmd == "q":
                    break
            except EOFError:
                break

    thread = threading.Thread(target=input_thread, daemon=True)
    thread.start()

    # 메인 루프
    tick_count = 0
    running = True

    while running:
        # 입력 처리
        while not input_queue.empty():
            cmd = input_queue.get()
            if cmd == "t":
                event_sim.generate_random_task()
            elif cmd == "e":
                event_sim.trigger_emergency()
            elif cmd == "p":
                event_sim.toggle_pause()
            elif cmd == "s":
                scheduler.print_status()
            elif cmd == "q":
                running = False
                break

        if not running:
            break

        # 트리 실행
        tick_count += 1
        print(f"\n--- Tick {tick_count} ---")
        scheduler.tick()

        time.sleep(0.5)

    scheduler.shutdown()
    print("\n[종료]")


# ============================================================
# 메인
# ============================================================
def main():
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "-i":
        run_interactive()
    else:
        run_scheduler(duration=25)


if __name__ == "__main__":
    main()
