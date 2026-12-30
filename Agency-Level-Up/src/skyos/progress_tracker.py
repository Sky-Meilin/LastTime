"""Lokaler, persistenter Aufgabenfortschritt für Agency-Level-Up."""

from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
import json
import os
from pathlib import Path
import tempfile
import threading
from typing import Optional


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    QUALITY_CHECK = "quality_check"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"


TRANSITIONS = {
    TaskStatus.PENDING: {TaskStatus.IN_PROGRESS, TaskStatus.ESCALATED},
    TaskStatus.IN_PROGRESS: {TaskStatus.QUALITY_CHECK, TaskStatus.FAILED, TaskStatus.ESCALATED},
    TaskStatus.QUALITY_CHECK: {TaskStatus.COMPLETED, TaskStatus.IN_PROGRESS, TaskStatus.FAILED, TaskStatus.ESCALATED},
    TaskStatus.FAILED: {TaskStatus.IN_PROGRESS, TaskStatus.ESCALATED},
    TaskStatus.ESCALATED: {TaskStatus.PENDING, TaskStatus.IN_PROGRESS},
    TaskStatus.COMPLETED: set(),
}


@dataclass
class Task:
    task_id: str
    target_module: str
    title: str
    directive: str
    status: TaskStatus = TaskStatus.PENDING
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)
    result_data: Optional[dict] = None
    error_log: Optional[str] = None


class ProgressTracker:
    def __init__(self, state_file_path="Agency-Level-Up/private-docs/state/active_tasks.json"):
        root = Path(__file__).resolve().parents[3]
        self.state_file = root / state_file_path
        self._lock = threading.RLock()

    @contextmanager
    def _transaction(self):
        # A separate lock file stays stable when the JSON file is replaced.
        with self._lock:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with self.state_file.with_suffix(".lock").open("a+b") as lock:
                if os.name == "nt":
                    import msvcrt
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    if os.name == "nt":
                        lock.seek(0)
                        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def _load(self):
        if not self.state_file.exists():
            return {}
        data = json.loads(self.state_file.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Ungültige Zustandsdatei")
        tasks = {}
        for key, value in data.items():
            value = dict(value)
            value["status"] = TaskStatus(value["status"])
            task = Task(**value)
            if task.task_id != key:
                raise ValueError("Inkonsistente Task-ID")
            tasks[key] = task
        return tasks

    def _save(self, tasks):
        data = {key: {**asdict(task), "status": task.status.value} for key, task in tasks.items()}
        encoded = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
        fd, name = tempfile.mkstemp(dir=self.state_file.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, self.state_file)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def create_task(self, task_id, target_module, title, directive):
        if not all(isinstance(s, str) and s.strip() for s in (task_id, target_module, title, directive)):
            raise ValueError("Task-Felder müssen nichtleere Zeichenketten sein")
        with self._transaction():
            tasks = self._load()
            if task_id in tasks:
                raise ValueError("Task-ID existiert bereits")
            task = Task(task_id, target_module, title, directive)
            tasks[task_id] = task
            self._save(tasks)
            return task

    def update_status(self, task_id, new_status, result_data=None, error_log=None):
        status = TaskStatus(new_status)
        if result_data is not None and not isinstance(result_data, dict):
            raise ValueError("result_data muss ein Objekt sein")
        if error_log is not None and not isinstance(error_log, str):
            raise ValueError("error_log muss eine Zeichenkette sein")
        with self._transaction():
            tasks = self._load()
            if task_id not in tasks:
                raise KeyError("Task existiert nicht")
            task = tasks[task_id]
            if status not in TRANSITIONS[task.status]:
                raise ValueError("Statusübergang nicht erlaubt")
            task.status = status
            task.updated_at = utc_now()
            if result_data is not None:
                task.result_data = result_data
            if error_log is not None:
                task.error_log = error_log
            self._save(tasks)
            return task

    def get_agency_overview(self):
        with self._transaction():
            tasks = self._load()
        overview = {}
        for task in tasks.values():
            overview.setdefault(task.target_module, []).append({
                "task_id": task.task_id, "title": task.title,
                "status": task.status.value, "updated_at": task.updated_at,
            })
        return overview
