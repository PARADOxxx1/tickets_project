from enum import Enum
from datetime import datetime, date
from dataclasses import dataclass
from typing import Optional

class TicketState(Enum):
    NEW = 'Новая'
    IN_PROGRESS = 'В работе'
    COMPLETED = 'Выполнена'

    @classmethod
    def get_allowed_transitions(cls):
        return {
            cls.NEW: [cls.IN_PROGRESS],
            cls.IN_PROGRESS: [cls.COMPLETED],
            cls.COMPLETED: []
        }

    @classmethod
    def can_transition(cls, from_status, to_status):
        return to_status in cls.get_allowed_transitions().get(from_status, [])

    @classmethod
    def from_string(cls, value):
        for status in cls:
            if status.value == value:
                return status
        raise ValueError(f"Неизвестный статус: {value}")


@dataclass
class Employee:
    keyid: Optional[int]
    fio: str
    dep: str
    spec: str


@dataclass
class Ticket:
    keyid: Optional[int]
    num: str
    startdat: datetime
    authorid: int
    execid: Optional[int]
    description: str
    enddat: date
    state: TicketState

    def change_status(self, new_state: TicketState) -> bool:
        if TicketState.can_transition(self.state, new_state):
            self.state = new_state
            return True
        return False

    def change_executor(self, new_exec_id: int) -> None:
        self.execid = new_exec_id

    def is_overdue(self) -> bool:
        return self.enddat < date.today() and self.state != TicketState.COMPLETED