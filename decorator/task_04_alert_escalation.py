from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, alert_message: str) -> None:
        pass


class InAppNotifier(Notifier):
    def send(self, alert_message: str) -> None:
        print(f"[In-App] {alert_message}")


class BaseNotifierDecorator(Notifier, ABC):
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def send(self, alert_message: str) -> None:
        self._notifier.send(alert_message)


class EmailNotifierDecorator(BaseNotifierDecorator):
    def __init__(self, notifier: Notifier, recipient: str) -> None:
        super().__init__(notifier)
        self._recipient = recipient

    def send(self, alert_message: str) -> None:
        super().send(alert_message)
        print(f"[Email -> {self._recipient}] {alert_message}")


class SmsNotifierDecorator(BaseNotifierDecorator):
    def __init__(self, notifier: Notifier, phone: str) -> None:
        super().__init__(notifier)
        self._phone = phone

    def send(self, alert_message: str) -> None:
        super().send(alert_message)
        print(f"[SMS -> {self._phone}] {alert_message}")


class SlackWebhookDecorator(BaseNotifierDecorator):
    def __init__(self, notifier: Notifier, channel: str) -> None:
        super().__init__(notifier)
        self._channel = channel

    def send(self, alert_message: str) -> None:
        super().send(alert_message)
        print(f"[Slack {self._channel}] {alert_message}")


def build_notifier_for_severity(severity: str) -> Notifier:
    notifier: Notifier = InAppNotifier()
    sev = severity.upper()
    if sev in {"MEDIUM", "HIGH", "CRITICAL"}:
        notifier = EmailNotifierDecorator(notifier, "oncall@example.com")
    if sev in {"HIGH", "CRITICAL"}:
        notifier = SlackWebhookDecorator(notifier, "#incidents")
    if sev == "CRITICAL":
        notifier = SmsNotifierDecorator(notifier, "+1-555-0199")
    return notifier


if __name__ == "__main__":
    build_notifier_for_severity("LOW").send("Minor disk usage notice")
    build_notifier_for_severity("CRITICAL").send("Primary database node unreachable")
