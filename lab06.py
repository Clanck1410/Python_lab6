import platform
import sys

# 01. Подготовительный эксперимент: кому принадлежит список

class DraftComputer:
    components: list[str] = []  # noqa: RUF012

    def __init__(self, name):
        self.name = name


class DraftComputerFixed:
    def __init__(self, name):
        self.name = name
        self.components = []

    def add_component(self, component):
        self.components.append(component)


def run_prep_experiment():
    first = DraftComputer("Учебный ПК")
    second = DraftComputer("Сервер")
    first.components.append("SSD")
    print("DraftComputer:")
    print(first.components)
    print(second.components)
    print(first.components is second.components)

    first_fixed = DraftComputerFixed("Учебный ПК")
    second_fixed = DraftComputerFixed("Сервер")
    first_fixed.components.append("SSD")
    print("\nDraftComputerFixed:")
    print(first_fixed.components)
    print(second_fixed.components)
    print(first_fixed.components is second_fixed.components)

    alias = first_fixed
    alias.components.append("RAM")
    print("\nПосле alias = first_fixed:")
    print(alias is first_fixed)
    print(first_fixed.components)
    print(second_fixed.components)


def run_practice_observations():
    obj1 = DraftComputerFixed("ПК-1")
    obj2 = DraftComputerFixed("ПК-2")
    obj1.add_component("SSD")
    DraftComputerFixed.add_component(obj2, "SSD")
    print("obj1.components:", obj1.components)
    print("obj2.components:", obj2.components)

    print("obj1.__dict__ до добавления room:", obj1.__dict__)
    obj1.room = "204"
    print("obj1.__dict__ после добавления room:", obj1.__dict__)
    print("obj2.__dict__:", obj2.__dict__)
    print("hasattr(obj2, 'room'):", hasattr(obj2, "room"))

    saved = obj1.components
    obj1.add_component("GPU")
    print("saved после add_component('GPU'):", saved)
    saved.append("PSU")
    print("obj1.components после saved.append('PSU'):", obj1.components)

# 03-05. Доработанный класс Computer и Вариант 4 (add_unique_component)

class Computer:
    """Модель компьютера с проверкой состояния и списком компонентов."""

    def __init__(self, name: str, memory_gb: int) -> None:
        if not isinstance(name, str):
            raise TypeError("Имя компьютера должно быть строкой")
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Имя компьютера не может быть пустым")
        self.name: str = cleaned_name
        self._memory_gb: int = 0
        self.memory_gb = memory_gb
        self._components: list[str] = []

    @property
    def memory_gb(self) -> int:
        return self._memory_gb

    @memory_gb.setter
    def memory_gb(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("Объём памяти должен быть целым числом (не bool)")
        if value <= 0:
            raise ValueError("Объём памяти должен быть положительным числом")
        self._memory_gb = value

    @property
    def components(self) -> tuple[str, ...]:
        return tuple(self._components)

    @staticmethod
    def _normalize_component(component: str) -> str:
        if not isinstance(component, str):
            raise TypeError("Название компонента должно быть строкой")
        cleaned = component.strip()
        if not cleaned:
            raise ValueError("Название компонента не может быть пустым")
        return cleaned

    def add_component(self, component: str) -> None:
        cleaned = self._normalize_component(component)
        self._components.append(cleaned)

    def add_unique_component(self, component: str) -> bool:
        """Добавляет компонент в конец списка, если такого названия ещё нет."""
        cleaned = self._normalize_component(component)
        if cleaned in self._components:
            return False
        self._components.append(cleaned)
        return True

    def __str__(self) -> str:
        return (
            f"{self.name}: {self._memory_gb} ГБ, компонентов: {len(self._components)}"
        )

    def __len__(self) -> int:
        return len(self._components)

    def __getitem__(self, index: int) -> str:
        return self._components[index]

# 06. Тестирование состояния и ошибок (10 тестовых сценариев)

def test_01_creation_and_normalization() -> None:
    pc = Computer("  Учебный ПК  ", 16)
    assert pc.name == "Учебный ПК"
    assert pc.memory_gb == 16
    assert pc.components == ()
    assert len(pc) == 0


def test_02_instance_independence() -> None:
    pc1 = Computer("ПК-1", 16)
    pc2 = Computer("ПК-2", 32)
    pc1.add_component("SSD")
    assert pc1.components == ("SSD",)
    assert pc2.components == ()


def test_03_add_and_snapshot() -> None:
    pc = Computer("Рабочая станция", 32)
    pc.add_component(" SSD ")
    saved = pc.components
    pc.add_component("GPU")
    pc.add_component("SSD")
    assert saved == ("SSD",)
    assert pc.components == ("SSD", "GPU", "SSD")


def test_04_str_len_and_indexing() -> None:
    empty_pc = Computer("Пустой ПК", 8)
    assert str(empty_pc) == "Пустой ПК: 8 ГБ, компонентов: 0"
    assert len(empty_pc) == 0
    try:
        _ = empty_pc[0]
    except IndexError:
        pass
    else:
        raise AssertionError("Ожидалось исключение IndexError для пустого объекта")

    pc = Computer("Учебный ПК", 16)
    pc.add_component("SSD")
    pc.add_component("GPU")
    assert str(pc) == "Учебный ПК: 16 ГБ, компонентов: 2"
    assert len(pc) == 2
    assert pc[0] == "SSD"
    assert pc[-1] == "GPU"
    try:
        _ = pc[2]
    except IndexError:
        pass
    else:
        raise AssertionError("Ожидалось исключение IndexError при выходе за границы")


def test_05_valid_memory_update() -> None:
    pc = Computer("Сервер", 16)
    pc.memory_gb = 64
    assert pc.memory_gb == 64


def test_06_invalid_memory() -> None:
    pc = Computer("Сервер", 32)
    for bad_value in (0, -8):
        try:
            pc.memory_gb = bad_value
        except ValueError:
            pass
        else:
            raise AssertionError("Ожидалось исключение ValueError")
        assert pc.memory_gb == 32

    try:
        pc.memory_gb = "32"  # type: ignore[assignment]
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось исключение TypeError для строки")
    assert pc.memory_gb == 32

    try:
        pc.memory_gb = True
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось исключение TypeError для bool")
    assert pc.memory_gb == 32

    for init_bad_val in (0, -16):
        try:
            Computer("ПК", init_bad_val)
        except ValueError:
            pass
        else:
            raise AssertionError("Ожидалось ValueError в конструкторе")

    try:
        Computer("ПК", "16")  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось TypeError для строки в конструкторе")

    try:
        Computer("ПК", True)
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось TypeError для bool в конструкторе")


def test_07_invalid_strings() -> None:
    for bad_name in ("", "   "):
        try:
            Computer(bad_name, 16)
        except ValueError:
            pass
        else:
            raise AssertionError("Ожидалось ValueError для пустого имени")

    try:
        Computer(123, 16)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось TypeError для нестрокового имени")

    pc = Computer("Учебный ПК", 16)
    pc.add_component("SSD")

    for bad_comp in ("", "   "):
        try:
            pc.add_component(bad_comp)
        except ValueError:
            pass
        else:
            raise AssertionError("Ожидалось ValueError для пустого компонента")
        assert pc.components == ("SSD",)

    try:
        pc.add_component(42)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось TypeError для нестрокового компонента")
    assert pc.components == ("SSD",)


def test_08_components_read_only() -> None:
    pc = Computer("Учебный ПК", 16)
    pc.add_component("SSD")
    try:
        pc.components = ("RAM",)  # type: ignore[misc]
    except AttributeError:
        pass
    else:
        raise AssertionError("Ожидалось AttributeError при записи в components")
    assert pc.components == ("SSD",)


def test_09_add_unique_component_basic() -> None:
    pc = Computer("Учебный ПК", 16)
    pc.add_component("SSD")
    pc.add_component("GPU")

    assert pc.add_unique_component(" SSD ") is False
    assert pc.components == ("SSD", "GPU")

    assert pc.add_unique_component("Wi-Fi") is True
    assert pc.components == ("SSD", "GPU", "Wi-Fi")

    # Проверка учёта регистра
    assert pc.add_unique_component("ssd") is True
    assert pc.components == ("SSD", "GPU", "Wi-Fi", "ssd")

    # Повторы, созданные обычным add_component, не удаляются
    pc_dup = Computer("ПК с повторами", 16)
    pc_dup.add_component("RAM")
    pc_dup.add_component("RAM")
    assert pc_dup.add_unique_component("RAM") is False
    assert pc_dup.components == ("RAM", "RAM")


def test_10_add_unique_component_edge_cases() -> None:
    # Пустой компьютер и нормализация аргумента
    pc = Computer("Новый ПК", 16)
    assert pc.add_unique_component("  NVMe  ") is True
    assert pc.components == ("NVMe",)

    # Повторный вызов с тем же названием
    assert pc.add_unique_component("NVMe") is False
    assert pc.add_unique_component(" NVMe ") is False
    assert pc.components == ("NVMe",)

    # Отсутствие совпадений
    assert pc.add_unique_component("Audio") is True
    assert pc.components == ("NVMe", "Audio")

    # Ошибочные данные: пустая строка и неверный тип
    for bad_comp in ("", "   "):
        try:
            pc.add_unique_component(bad_comp)
        except ValueError:
            pass
        else:
            raise AssertionError("Ожидалось ValueError для пустой строки")
        assert pc.components == ("NVMe", "Audio")

    try:
        pc.add_unique_component(100)  # type: ignore[arg-type]
    except TypeError:
        pass
    else:
        raise AssertionError("Ожидалось TypeError для нестрокового аргумента")
    assert pc.components == ("NVMe", "Audio")

# 07. Эксперимент: обычный объект и __slots__

class RegularPoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class SlottedPoint:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y


def run_slots_experiment():
    print(f"Python: {platform.python_version()} ({platform.python_implementation()})")

    reg = RegularPoint(1, 2)
    slot = SlottedPoint(1, 2)

    reg_size = sys.getsizeof(reg)
    reg_dict_size = sys.getsizeof(reg.__dict__)
    slot_size = sys.getsizeof(slot)

    reg.x = 10
    slot.x = 10
    print(f"1. Изменение x: RegularPoint.x={reg.x}, SlottedPoint.x={slot.x}")

    reg.xx = 99
    try:
        slot.xx = 99
    except AttributeError as exc:
        slot_xx_result = f"AttributeError: {exc}"
    else:
        slot_xx_result = f"Успешно: {slot.xx}"
    print(
        f"2. Новый атрибут xx: RegularPoint.xx={reg.xx}, SlottedPoint -> {slot_xx_result}"
    )

    print(
        f"3. Наличие __dict__: RegularPoint={hasattr(reg, '__dict__')}, "
        f"SlottedPoint={hasattr(slot, '__dict__')}"
    )

    reg.x = "строка"
    slot.x = "строка"
    print(f"4. Запись строки в x: RegularPoint.x={reg.x!r}, SlottedPoint.x={slot.x!r}")

    print(f"5. sys.getsizeof(reg) = {reg_size} байт")
    print(f"   sys.getsizeof(reg.__dict__) = {reg_dict_size} байт")
    print(f"   sys.getsizeof(slot) = {slot_size} байт")


if __name__ == "__main__":
    run_prep_experiment()
    run_practice_observations()

    test_01_creation_and_normalization()
    test_02_instance_independence()
    test_03_add_and_snapshot()
    test_04_str_len_and_indexing()
    test_05_valid_memory_update()
    test_06_invalid_memory()
    test_07_invalid_strings()
    test_08_components_read_only()
    test_09_add_unique_component_basic()
    test_10_add_unique_component_edge_cases()
    print("\nВсе 10 тестовых сценариев успешно пройдены!")

    run_slots_experiment()
