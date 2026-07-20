import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Optional, Dict
from db_obj import Employee, Ticket, TicketState
from conf import Config

class Database:
    def __init__(self):
        self.host = Config.DB_HOST
        self.port = Config.DB_PORT
        self.dbname = Config.DB_NAME
        self.user = Config.DB_USER
        self.password = Config.DB_PASSWORD
        self.timeout = Config.CONNECT_TIMEOUT

    def get_connection(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.dbname,
            user=self.user,
            password=self.password,
            connect_timeout=self.timeout
        )

    def get_employees(self,
                                    employee_id: int = None,
                                    full_name: str = None,
                                    department: str = None,
                                    speciality: str = None) -> List[Employee]:
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """SELECT * FROM employees"""
                params = []
                conditions = []

                if employee_id:
                    conditions.append("keyid = %s")
                    params.append(employee_id)

                if department:
                    conditions.append("dep = %s")
                    params.append(department)

                if full_name is not None:
                    conditions.append("fio = %s")
                    params.append(full_name)

                if speciality is not None:
                    conditions.append("spec = %s")
                    params.append(speciality)

                if conditions:
                    query += " WHERE " + " AND ".join(conditions)

                query += " ORDER BY fio"

                cur.execute(query, params)
                rows = cur.fetchall()

                return [
                    Employee(
                        keyid=row['keyid'],
                        fio=row['fio'],
                        dep=row['dep'],
                        spec=row['spec']
                    ) for row in rows
                ]

    def update_ticket_status(self, ticket_id: int, new_status: TicketState) -> bool:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE tickets SET state = %s WHERE keyid = %s",
                    (new_status.value, ticket_id)
                )
                conn.commit()
                return cur.rowcount > 0

    def update_ticket_executor(self, ticket_id: int, executor_id: int) -> bool:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE tickets SET execid = %s WHERE keyid = %s",
                    (executor_id, ticket_id)
                )
                conn.commit()
                return cur.rowcount > 0

    def get_tickets(
            self,
            ticket_id: int = None,
            status: Optional[TicketState] = None,
            executor_id: Optional[int] = None,
            department: Optional[str] = None,
            overdue_only: bool = False,
            limit: Optional[int] = None
        ):
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                query = """
                    SELECT 
                        t.*,
                        e.fio as executor_fio,
                        e.dep as executor_dep,
                        e.spec as executor_spec
                    FROM tickets t 
                    LEFT JOIN employees e ON t.execid = e.keyid
                """
                params = []
                conditions = []

                if ticket_id:
                    conditions.append("t.keyid = %s")
                    params.append(ticket_id)

                if department:
                    conditions.append("e.dep = %s")
                    params.append(department)

                if status is not None:
                    conditions.append("t.state = %s")
                    params.append(status.value)

                if executor_id is not None:
                    conditions.append("t.execid = %s")
                    params.append(executor_id)

                if overdue_only:
                    conditions.append("t.enddat < CURRENT_DATE")
                    if status is None:
                        conditions.append("t.state != 'Выполнена'")

                if conditions:
                    query += " WHERE " + " AND ".join(conditions)

                query += " ORDER BY t.enddat"

                if limit is not None:
                    query += " LIMIT %s"
                    params.append(limit)

                cur.execute(query, params)
                rows = cur.fetchall()

                tickets = []
                for row in rows:
                    ticket = Ticket(
                        keyid=row['keyid'],
                        num=row['num'],
                        startdat=row['startdat'],
                        authorid=row['authorid'],
                        execid=row['execid'],
                        description=row['description'],
                        enddat=row['enddat'],
                        state=TicketState.from_string(row['state'])
                    )

                    ticket.executor_fio = row['executor_fio']
                    ticket.executor_dep = row['executor_dep']
                    ticket.executor_spec = row['executor_spec']
                    tickets.append(ticket)

                return tickets

    def get_overdue_tickets_for_executor(self, executor_id: int) -> List[Ticket]:
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT * FROM tickets
                    WHERE execid = %s
                        AND state = 'В работе'
                        AND enddat < CURRENT_DATE
                    ORDER BY enddat
                """, (executor_id,))

                rows = cur.fetchall()
                return [
                    Ticket(
                        keyid=row['keyid'],
                        num=row['num'],
                        startdat=row['startdat'],
                        authorid=row['authorid'],
                        execid=row['execid'],
                        description=row['description'],
                        enddat=row['enddat'],
                        state=TicketState.from_string(row['state'])
                    ) for row in rows
                ]

    def get_tickets_count_by_status(self) -> Dict[str, int]:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT state, COUNT(*) as count
                    FROM tickets
                    GROUP BY state
                """)
                return {row[0]: row[1] for row in cur.fetchall()}

    def get_overdue_tickets_count(self) -> int:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*)
                    FROM tickets
                    WHERE enddat < CURRENT_DATE AND state != 'Выполнена'
                """)
                return cur.fetchone()[0]

    def get_completed_by_executor(self) -> List[Dict]:
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT 
                        e.fio,
                        e.dep,
                        COUNT(t.keyid) as completed_count
                    FROM tickets t
                    JOIN employees e ON t.execid = e.keyid
                    WHERE t.state = 'Выполнена'
                    GROUP BY e.keyid, e.fio, e.dep
                    ORDER BY completed_count DESC
                """)
                return [
                    {
                        'fio': row[0],
                        'dep': row[1],
                        'completed_count': row[2]
                    } for row in cur.fetchall()
                ]