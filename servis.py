from typing import List, Optional
from db_obj import Ticket, TicketState
from db import Database

class TicketService:
    def __init__(self):
        self.db = Database()

    def get_all_employees(self):
        return self.db.get_employees()

    def get_employee(self, employee_id: int):
        return self.db.get_employees(employee_id=employee_id)

    def get_employees_by_department(self, department: str):
        return self.db.get_employees(department=department)

    def change_ticket_status(self, ticket_id: int, new_status: TicketState) -> bool:
        ticket = self.db.get_tickets(ticket_id=ticket_id)
        if not ticket:
            return False

        if ticket.change_status(new_status):
            return self.db.update_ticket_status(ticket_id, new_status)
        return False

    def change_ticket_executor(self, ticket_id: int, executor_id: int) -> bool:
        ticket = self.db.get_tickets(ticket_id=ticket_id)
        if not ticket:
            return False

        ticket.change_executor(executor_id)
        return self.db.update_ticket_executor(ticket_id, executor_id)

    def get_tickets(
            self,
            ticket_id: int = None,
            status: Optional[TicketState] = None,
            executor_id: Optional[int] = None,
            department: Optional[str] = None,
            overdue_only: bool = False,
            limit: Optional[int] = None
    ):
        return self.db.get_tickets(
            ticket_id=ticket_id,
            status=status,
            executor_id=executor_id,
            department=department,
            overdue_only=overdue_only,
            limit=limit
        )

    def get_overdue_tickets_for_executor(self, executor_id: int) -> List[Ticket]:
        return self.db.get_overdue_tickets_for_executor(executor_id)