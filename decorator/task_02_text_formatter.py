from abc import ABC, abstractmethod


class TextComponent(ABC):
    @abstractmethod
    def render(self) -> str:
        pass


class PlainText(TextComponent):
    def __init__(self, text: str) -> None:
        self._text = text

    def render(self) -> str:
        return self._text


class TextDecorator(TextComponent, ABC):
    def __init__(self, component: TextComponent) -> None:
        self._component = component


class BoldDecorator(TextDecorator):
    def render(self) -> str:
        return f"**{self._component.render()}**"


class ItalicDecorator(TextDecorator):
    def render(self) -> str:
        return f"*{self._component.render()}*"


class UpperCaseDecorator(TextDecorator):
    def render(self) -> str:
        return self._component.render().upper()


if __name__ == "__main__":
    bold_then_upper: TextComponent = UpperCaseDecorator(BoldDecorator(PlainText("hello world")))
    upper_then_bold: TextComponent = BoldDecorator(UpperCaseDecorator(PlainText("hello world")))
    italic_wrapped: TextComponent = ItalicDecorator(bold_then_upper)

    print("Upper(Bold(text)):", bold_then_upper.render())
    print("Bold(Upper(text)):", upper_then_bold.render())
    print("Italic(Upper(Bold(text))):", italic_wrapped.render())
