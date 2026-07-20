from servis import TicketService
from reports import ReportGenerator
from conf import Config
from db_obj import TicketState
import time
import os


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def print_menu():
    print("\n" + "=" * 60)
    print(" СИСТЕМА УЧЁТА ЗАЯВОК СОТРУДНИКОВ")
    print("=" * 60)
    print("\nГЛАВНОЕ МЕНЮ:")
    print("  1. Просмотр всех заявок")
    print("  2. Фильтрация заявок")
    print("  3. Изменение статуса заявки")
    print("  4. Изменение исполнителя заявки")
    print("  5. Просмотр сотрудников")
    print("  6. Отчёты")
    print("  7. Проверка производительности")
    print("  0. Выход")
    print("\n" + "-" * 60)


def view_all_tickets(service: TicketService):
    clear_screen()
    print_header("ВСЕ ЗАЯВКИ")

    page = 1
    per_page = 10

    while True:
        offset = (page - 1) * per_page
        tickets = service.get_tickets(limit=per_page)

        if not tickets:
            print("\nЗаявок не найдено")
            break

        print(f"\nСтраница {page}")
        print("-" * 60)
        print(f"{'ID':<5} {'Номер':<15} {'Статус':<12} {'Исполнитель':<30} {'Срок':<12}")
        print("-" * 60)

        for ticket in tickets:
            executor_name = ticket.executor_fio
            print(f"{ticket.keyid:<5} {ticket.num:<15} {ticket.state.value:<12} "
                  f"{executor_name[:30]:<30} {ticket.enddat}")

        print("-" * 60)
        print(f"Показано заявок: {len(tickets)}")

        action = input("\n[n] следующая страница, [p] предыдущая, [m] меню: ").lower()
        if action == 'n':
            page += 1
        elif action == 'p' and page > 1:
            page -= 1
        elif action == 'm':
            break


def filter_tickets(service: TicketService):
    clear_screen()
    print_header("ФИЛЬТРАЦИЯ ЗАЯВОК")

    print("\nВыберите фильтр:")
    print("  1. По статусу")
    print("  2. По исполнителю")
    print("  3. По подразделению")
    print("  4. Просроченные")
    print("  0. Назад")

    choice = input("\nВаш выбор: ")

    status = None
    executor_id = None
    department = None
    overdue_only = False

    if choice == '1':
        print("\nСтатусы:")
        print("  1. Новая")
        print("  2. В работе")
        print("  3. Выполнена")
        status_choice = input("Выберите статус: ")

        if status_choice == '1':
            status = TicketState.NEW
        elif status_choice == '2':
            status = TicketState.IN_PROGRESS
        elif status_choice == '3':
            status = TicketState.COMPLETED
        else:
            print("Неверный выбор")
            return

    elif choice == '2':
        employees = service.get_all_employees()
        print("\nСписок сотрудников (первые 20):")
        for emp in employees[:20]:
            print(f"  {emp.keyid}. {emp.fio} ({emp.dep})")
        if len(employees) > 20:
            print(f"  ... и ещё {len(employees) - 20} сотрудников")

        try:
            executor_id = int(input("\nВведите ID исполнителя: "))
        except ValueError:
            print("Неверный ID")
            return

    elif choice == '3':
        employees = service.get_all_employees()
        departments = list(set(emp.dep for emp in employees))
        print("\nПодразделения:")
        for i, dept in enumerate(departments, 1):
            print(f"  {i}. {dept}")

        try:
            dept_choice = int(input("Выберите подразделение: ")) - 1
            if 0 <= dept_choice < len(departments):
                department = departments[dept_choice]
            else:
                print("Неверный выбор")
                return
        except ValueError:
            print("Неверный ввод")
            return

    elif choice == '4':
        overdue_only = True

    elif choice == '0':
        return

    else:
        print("Неверный выбор")
        return

    tickets = service.get_tickets(
        status=status,
        executor_id=executor_id,
        department=department,
        overdue_only=overdue_only,
        limit=20
    )

    print("\n" + "-" * 70)
    print(f"{'ID':<5} {'Номер':<15} {'Статус':<12} {'Срок':<12}")
    print("-" * 70)

    for ticket in tickets:
        print(f"{ticket.keyid:<5} {ticket.num:<15} {ticket.state.value:<12} {ticket.enddat}")

    print("-" * 70)
    print(f"Найдено заявок: {len(tickets)}")

    input("\nНажмите Enter для продолжения...")


def change_ticket_status(service: TicketService):
    clear_screen()
    print_header("ИЗМЕНЕНИЕ СТАТУСА ЗАЯВКИ")

    try:
        ticket_id = int(input("Введите ID заявки: "))
    except ValueError:
        print("Неверный ID")
        return

    ticket = service.get_tickets(ticket_id=ticket_id)
    if not ticket:
        print(f"Заявка с ID {ticket_id} не найдена")
        return

    print(f"\nТекущая заявка:")
    print(f"  Номер: {ticket.num}")
    print(f"  Статус: {ticket.state.value}")
    print(f"  Срок: {ticket.enddat}")

    print("\nДоступные статусы:")
    print("  1. Новая")
    print("  2. В работе")
    print("  3. Выполнена")

    try:
        status_choice = int(input("Выберите новый статус: "))
        if status_choice == 1:
            new_status = TicketState.NEW
        elif status_choice == 2:
            new_status = TicketState.IN_PROGRESS
        elif status_choice == 3:
            new_status = TicketState.COMPLETED
        else:
            print("Неверный выбор")
            return
    except ValueError:
        print("Неверный ввод")
        return

    success = service.change_ticket_status(ticket_id, new_status)

    if success:
        print(f"\nСтатус заявки #{ticket_id} изменён на '{new_status.value}'")
    else:
        print(f"\nНевозможно изменить статус с '{ticket.state.value}' на '{new_status.value}'")

    input("\nНажмите Enter для продолжения...")


def change_ticket_executor(service: TicketService):
    clear_screen()
    print_header("ИЗМЕНЕНИЕ ИСПОЛНИТЕЛЯ ЗАЯВКИ")

    try:
        ticket_id = int(input("Введите ID заявки: "))
    except ValueError:
        print("Неверный ID")
        return

    ticket = service.get_tickets(ticket_id=ticket_id)
    if not ticket:
        print(f"Заявка с ID {ticket_id} не найдена")
        return

    print(f"\nТекущая заявка:")
    print(f"  Номер: {ticket.num}")
    print(f"  Исполнитель ID: {ticket.execid or 'Не назначен'}")

    employees = service.get_all_employees()
    print("\nСписок сотрудников (первые 20):")
    for emp in employees[:20]:
        print(f"  {emp.keyid}. {emp.fio} ({emp.dep})")
    if len(employees) > 20:
        print(f"  ... и ещё {len(employees) - 20} сотрудников")

    try:
        executor_id = int(input("\nВведите ID нового исполнителя: "))
    except ValueError:
        print("Неверный ID")
        return

    success = service.change_ticket_executor(ticket_id, executor_id)

    if success:
        employee = service.get_employee(executor_id)
        print(f"\nИсполнитель заявки #{ticket_id} изменён на {employee.fio}")
    else:
        print(f"\nНе удалось изменить исполнителя")

    input("\nНажмите Enter для продолжения...")


def view_employees(service: TicketService):
    clear_screen()
    print_header("СПИСОК СОТРУДНИКОВ")

    employees = service.get_all_employees()

    if not employees:
        print("Сотрудников не найдено")
        return

    print("\n" + "-" * 70)
    print(f"{'ID':<5} {'ФИО':<30} {'Подразделение':<15} {'Должность':<15}")
    print("-" * 70)

    for emp in employees:
        print(f"{emp.keyid:<5} {emp.fio[:30]:<30} {emp.dep[:15]:<15} {emp.spec[:15]:<15}")

    print("-" * 70)
    print(f"Всего сотрудников: {len(employees)}")

    input("\nНажмите Enter для продолжения...")


def view_reports(service: TicketService):
    clear_screen()
    print_header("ОТЧЁТЫ")

    report_gen = ReportGenerator()

    status_report = report_gen.get_status_report()
    print("\nРАСПРЕДЕЛЕНИЕ ПО СТАТУСАМ:")
    print("-" * 40)
    total = 0
    for status, count in status_report.items():
        print(f"  {status}: {count:,}")
        total += count
    print("-" * 40)
    print(f"  Итого: {total:,}")

    overdue_count = report_gen.get_overdue_count()
    print(f"\nПРОСРОЧЕННЫХ ЗАЯВОК: {overdue_count:,}")

    completed_by_executor = report_gen.get_completed_by_executor()
    print(f"\nТОП-10 ИСПОЛНИТЕЛЕЙ:")
    print("-" * 60)
    for i, item in enumerate(completed_by_executor[:10], 1):
        print(f"  {i:2}. {item['fio'][:30]:30} | {item['dep'][:12]:12} | "
              f"{item['completed_count']:>6} заявок")

    input("\nНажмите Enter для продолжения...")


def test_performance(service: TicketService):
    clear_screen()
    print_header("ТЕСТ ПРОИЗВОДИТЕЛЬНОСТИ")

    employees = service.get_all_employees()
    if not employees:
        print("Нет сотрудников для теста")
        return

    print("Выберите исполнителя для теста (первые 10):")
    for emp in employees[:10]:
        print(f"  {emp.keyid}. {emp.fio}")
    if len(employees) > 10:
        print(f"  ... и ещё {len(employees) - 10} сотрудников")

    try:
        executor_id = int(input("\nВведите ID исполнителя: "))
    except ValueError:
        print("Неверный ID")
        return

    print("\nЗамер времени выполнения запроса...")
    print("Запрос: просроченные заявки исполнителя в статусе 'В работе'")
    print("-" * 40)

    db = service.db
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT indexname FROM pg_indexes 
                WHERE tablename = 'tickets' 
                AND indexname = 'idx_tickets_exec_enddat_state'
            """)
            has_index = cur.fetchone() is not None
            print(f"Индекс idx_tickets_exec_enddat_state существует: {has_index}")

    iterations = 5
    times = []
    count = 0

    for i in range(iterations):
        start = time.time()
        result = service.get_overdue_tickets_for_executor(executor_id)
        elapsed = time.time() - start
        times.append(elapsed)

        if i == 0:
            count = len(result)

        print(f"  Попытка {i + 1}: {elapsed:.4f} сек")

    avg_time = sum(times) / len(times)

    print("-" * 40)
    print(f"\nРЕЗУЛЬТАТЫ:")
    print(f"  Исполнитель ID: {executor_id}")
    print(f"  Просроченных заявок: {count}")
    print(f"  Среднее время: {avg_time:.4f} сек")
    print(f"  Минимальное время: {min(times):.4f} сек")
    print(f"  Максимальное время: {max(times):.4f} сек")

    input("\nНажмите Enter для продолжения...")


def main():
    print("=" * 60)
    print(f"Подключение к БД: {Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}")
    print("=" * 60)

    try:
        service = TicketService()
        report_gen = ReportGenerator()

        with service.db.get_connection() as conn:
            pass
        print("Подключение к базе данных установлено")
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
        return

    while True:
        clear_screen()
        print_menu()

        choice = input("\nВыберите действие: ")

        if choice == '1':
            view_all_tickets(service)
        elif choice == '2':
            filter_tickets(service)
        elif choice == '3':
            change_ticket_status(service)
        elif choice == '4':
            change_ticket_executor(service)
        elif choice == '5':
            view_employees(service)
        elif choice == '6':
            view_reports(service)
        elif choice == '7':
            test_performance(service)
        elif choice == '0':
            print("\nДо свидания!")
            break
        else:
            print("\nНеверный выбор. Попробуйте снова.")
            time.sleep(1)


if __name__ == "__main__":
    main()