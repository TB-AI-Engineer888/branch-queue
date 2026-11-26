from collections import deque
from datetime import datetime

SERVICE_TYPES = ("deposit", "withdrawal", "account_management")


class Ticket:
    def __init__(self, number, client_name, service_type, issued_at):
        self.number = number
        self.client_name = client_name
        self.service_type = service_type
        self.issued_at = issued_at

    def __str__(self):
        issued = self.issued_at.isoformat(sep=" ", timespec="seconds")
        return f"{self.number}  {self.client_name}  {self.service_type}  {issued}"


class BranchQueue:
    def __init__(self):
        self._queues = {service: deque() for service in SERVICE_TYPES}
        self._next_number = 1

    def issue_ticket(self, client_name, service_type):
        if service_type not in self._queues:
            raise ValueError(
                f"Invalid service type: {service_type}. "
                "Valid service types: deposit, withdrawal, account_management."
            )
        ticket = Ticket(self._next_number, client_name, service_type, datetime.now())
        self._next_number += 1
        self._queues[service_type].append(ticket)
        return ticket

    def call_next(self, service_type):
        queue = self._queue_for(service_type)
        if not queue:
            return None
        return queue.popleft()

    def peek_next(self, service_type):
        queue = self._queue_for(service_type)
        if not queue:
            return None
        return queue[0]

    def list_waiting(self):
        return {service: list(self._queues[service]) for service in SERVICE_TYPES}

    def stats(self):
        counts = {service: len(self._queues[service]) for service in SERVICE_TYPES}
        counts["overall"] = sum(counts[service] for service in SERVICE_TYPES)
        return counts

    def _queue_for(self, service_type):
        if service_type not in self._queues:
            raise ValueError(
                f"Invalid service type: {service_type}. "
                "Valid service types: deposit, withdrawal, account_management."
            )
        return self._queues[service_type]


def _prompt(text):
    try:
        return input(text).strip()
    except EOFError:
        print()
        return None


def _read_service():
    service_type = _prompt("Service type (deposit, withdrawal, account_management): ")
    if service_type is None:
        return None
    if service_type not in SERVICE_TYPES:
        print(
            f"Invalid service type: {service_type}. "
            "Valid service types: deposit, withdrawal, account_management."
        )
        return False
    return service_type


def _print_waiting(grouped):
    for service in SERVICE_TYPES:
        print(service)
        waiting = grouped[service]
        if not waiting:
            print("  (none)")
            continue
        for ticket in waiting:
            print(f"  {ticket}")


def _print_stats(counts):
    for service in SERVICE_TYPES:
        print(f"{service}: {counts[service]}")
    print(f"overall: {counts['overall']}")


def main():
    branch = BranchQueue()
    while True:
        print()
        print("1. Issue ticket")
        print("2. Call next")
        print("3. Peek next")
        print("4. List all waiting")
        print("5. Global stats")
        print("0. Exit")
        choice = _prompt("Select: ")
        if choice is None or choice == "0":
            return
        if choice == "1":
            client_name = _prompt("Client name: ")
            if client_name is None:
                return
            service_type = _read_service()
            if service_type is None:
                return
            if service_type is False:
                continue
            ticket = branch.issue_ticket(client_name, service_type)
            print(ticket)
        elif choice == "2":
            service_type = _read_service()
            if service_type is None:
                return
            if service_type is False:
                continue
            ticket = branch.call_next(service_type)
            if ticket is None:
                print(f"No client is waiting for {service_type}.")
            else:
                print(ticket)
        elif choice == "3":
            service_type = _read_service()
            if service_type is None:
                return
            if service_type is False:
                continue
            ticket = branch.peek_next(service_type)
            if ticket is None:
                print(f"No client is waiting for {service_type}.")
            else:
                print(ticket)
        elif choice == "4":
            _print_waiting(branch.list_waiting())
        elif choice == "5":
            _print_stats(branch.stats())
        else:
            print("Invalid option.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
