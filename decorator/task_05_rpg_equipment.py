from abc import ABC, abstractmethod


class Combatant(ABC):
    @abstractmethod
    def get_attack_power(self) -> int:
        pass

    @abstractmethod
    def get_defense_rating(self) -> int:
        pass


class BaseWarrior(Combatant):
    def get_attack_power(self) -> int:
        return 20

    def get_defense_rating(self) -> int:
        return 15


class EquipmentDecorator(Combatant, ABC):
    def __init__(self, combatant: Combatant, is_temporary: bool = False) -> None:
        self._combatant = combatant
        self.is_temporary = is_temporary

    def unwrap_temporary_buffs(self) -> Combatant:
        inner = (
            self._combatant.unwrap_temporary_buffs()
            if isinstance(self._combatant, EquipmentDecorator)
            else self._combatant
        )
        if self.is_temporary:
            return inner
        self._combatant = inner
        return self


class SteelArmorDecorator(EquipmentDecorator):
    def __init__(self, combatant: Combatant) -> None:
        super().__init__(combatant, is_temporary=False)

    def get_attack_power(self) -> int:
        return self._combatant.get_attack_power()

    def get_defense_rating(self) -> int:
        return self._combatant.get_defense_rating() + 25


class FlamingSwordDecorator(EquipmentDecorator):
    def __init__(self, combatant: Combatant) -> None:
        super().__init__(combatant, is_temporary=False)

    def get_attack_power(self) -> int:
        return self._combatant.get_attack_power() + 18

    def get_defense_rating(self) -> int:
        return self._combatant.get_defense_rating()


class TemporaryShieldSpell(EquipmentDecorator):
    def __init__(self, combatant: Combatant, bonus_defense: int = 30) -> None:
        super().__init__(combatant, is_temporary=True)
        self._bonus_defense = bonus_defense

    def get_attack_power(self) -> int:
        return self._combatant.get_attack_power()

    def get_defense_rating(self) -> int:
        return self._combatant.get_defense_rating() + self._bonus_defense


if __name__ == "__main__":
    hero: Combatant = BaseWarrior()
    hero = SteelArmorDecorator(hero)
    hero = FlamingSwordDecorator(hero)
    hero = TemporaryShieldSpell(hero, bonus_defense=30)

    print("Buffed -> ATK:", hero.get_attack_power(), "DEF:", hero.get_defense_rating())
    if isinstance(hero, EquipmentDecorator):
        hero = hero.unwrap_temporary_buffs()
    print("After spell expires -> ATK:", hero.get_attack_power(), "DEF:", hero.get_defense_rating())
