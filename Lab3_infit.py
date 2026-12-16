"""
Лабораторная работа №3. Вариант 59: Лифт + Нормальный алгоритм Маркова.

Состояния: STOP (стоит на этаже), UP (едет вверх), DOWN (едет вниз), OPEN (двери открыты)
События:   call_here (вызов на этом этаже), call_up (вызов сверху),
           call_down (вызов снизу), arrived (приехали), timer (таймер)
"""
import time

STATES = ["STOP", "UP", "DOWN", "OPEN"]
EVENTS = ["call_here", "call_up", "call_down", "arrived", "timer"]

# ---------- Шаг 1. Таблица переходов (одна для обоих автоматов) ----------
TRANSITIONS = {
    "STOP": {"call_here": "OPEN", "call_up": "UP", "call_down": "DOWN",
             "arrived": "STOP", "timer": "STOP"},
    "UP":   {"call_here": "UP", "call_up": "UP", "call_down": "UP",
             "arrived": "OPEN", "timer": "UP"},
    "DOWN": {"call_here": "DOWN", "call_up": "DOWN", "call_down": "DOWN",
             "arrived": "OPEN", "timer": "DOWN"},
    "OPEN": {"call_here": "OPEN", "call_up": "OPEN", "call_down": "OPEN",
             "arrived": "OPEN", "timer": "STOP"},
}


# ---------- Шаг 2. Проверка ДКА/НКА ----------
def is_dfa(table):
    """ДКА: из каждого состояния по каждому символу ровно один переход."""
    for s in STATES:
        for e in EVENTS:
            if e not in table[s]:
                return False
            if isinstance(table[s][e], (set, list)):
                return False
    return True


# ---------- Шаг 3. Автомат Мура: выход зависит только от состояния ----------
class MooreMachine:
    OUTPUT = {
        "STOP": "Двери закрыты, ожидание",
        "UP": "Мотор: вверх",
        "DOWN": "Мотор: вниз",
        "OPEN": "Двери открыты",
    }

    def __init__(self):
        self.state = "STOP"

    def step(self, event):
        self.state = TRANSITIONS[self.state][event]

    def get_output(self):
        return self.OUTPUT[self.state]


# ---------- Шаг 4. Автомат Мили: выход зависит от состояния и входа ----------
class MealyMachine:
    OUTPUT = {
        ("STOP", "call_here"): "Открыть двери",
        ("STOP", "call_up"): "Закрыть двери, ехать вверх",
        ("STOP", "call_down"): "Закрыть двери, ехать вниз",
        ("UP", "arrived"): "Остановить мотор, открыть двери",
        ("DOWN", "arrived"): "Остановить мотор, открыть двери",
        ("OPEN", "timer"): "Закрыть двери",
    }

    def __init__(self):
        self.state = "STOP"

    def process(self, event):
        out = self.OUTPUT.get((self.state, event), "Нет действия")
        self.state = TRANSITIONS[self.state][event]
        return out


# ---------- Шаг 5. Сравнение и таймер ----------
def compare(n=10_000):
    seq = [EVENTS[i % len(EVENTS)] for i in range(n)]

    moore = MooreMachine()
    t0 = time.perf_counter()
    for ev in seq:
        moore.step(ev)
        moore.get_output()
    t_moore = time.perf_counter() - t0

    mealy = MealyMachine()
    t0 = time.perf_counter()
    for ev in seq:
        mealy.process(ev)
    t_mealy = time.perf_counter() - t0
    return t_moore, t_mealy


# ---------- Шаг 6. Нормальный алгоритм Маркова: двоичное число -> палочки ----------
MARKOV_RULES = [
    ("|0", "0||", False),  # удвоить палочки при переходе через разряд
    ("1", "0|", False),    # единица -> маркер 0 и палочка
    ("0", "", False),      # убрать лишние нули
]


def markov(word, rules=MARKOV_RULES, trace=False):
    while True:
        for old, new, final in rules:
            pos = word.find(old)
            if pos != -1:
                word = word[:pos] + new + word[pos + len(old):]
                if trace:
                    print(f"  {old!r}->{new!r}: {word}")
                if final:
                    return word
                break
        else:
            return word


# ================= МЕНЮ =================
def show_transitions():
    print("\nТаблица переходов:\n")
    header = f"{'Состояние':^12}" + "".join(f"{e:^12}" for e in EVENTS)
    print(header)
    print("-" * (len(header)))
    for s in STATES:
        row = f"{s:^12}" + "".join(f"{TRANSITIONS[s][e]:^12}" for e in EVENTS)
        print(row)


def run_scenario(moore, mealy, scenario):
    print("\nСценарий:", scenario, "\n")
    header = (f"{'Cобытие':^10}| {'Мур (состояние: выход)':^34}| {'Мили':^30}")
    print(header)
    print("-" * (len(header)))
    for ev in scenario:
        moore.step(ev)
        out_mealy = mealy.process(ev)
        print(f"{ev:^10}| {moore.state + ': ' + moore.get_output():^34}| {out_mealy:^30}")


def menu_scenario(moore, mealy):
    print("\nВведите события через пробел. Доступно:", ", ".join(EVENTS))
    raw = input("События: ").strip()
    if not raw:
        print("Пустой ввод — отмена.")
        return
    scenario = raw.split()
    bad = [e for e in scenario if e not in EVENTS]
    if bad:
        print("Неизвестные события:", ", ".join(bad))
        return
    run_scenario(moore, mealy, scenario)


def menu_markov():
    print("\nНормальный алгоритм Маркова: двоичное -> палочки")
    b = input("Введите двоичное число (например, 101): ").strip()
    if not b or any(c not in "01" for c in b):
        print("Нужна непустая строка из 0 и 1.")
        return
    trace = input("Показать трассировку? (да/нет): ").strip().lower() in ("д", "y", "yes", "да")
    res = markov(b, trace=trace)
    print(f"Результат: {res}")
    print(f"Ожидается {int(b, 2)} палочек, получено {len(res)}")


def main():
    moore = MooreMachine()
    mealy = MealyMachine()

    while True:
        print("\n" + "=" * 60)
        print("ЛАБОРАТОРНАЯ РАБОТА №3 — ВАРИАНТ 59 (Лифт + Марков)")
        print("=" * 60)
        print(f"Текущее состояние: Мур={moore.state}, Мили={mealy.state}")
        print("1. Показать таблицу переходов")
        print("2. Проверить тип автомата (ДКА/НКА)")
        print("3. Прогнать сценарий (ввести события)")
        print("4. Показать текущий выход обоих автоматов")
        print("5. Сбросить автоматы в STOP")
        print("6. Замер производительности (10 000 событий)")
        print("7. Алгоритм Маркова (двоичное -> палочки)")
        print("0. Выход")
        choice = input("Выбор: ").strip()

        if choice == "0":
            print("Выход.")
            break
        elif choice == "1":
            show_transitions()
        elif choice == "2":
            print("\nТип автомата:", "ДКА" if is_dfa(TRANSITIONS) else "НКА")
            print("Автомат", "детерминирован." if is_dfa(TRANSITIONS) else "недетерминирован.")
        elif choice == "3":
            menu_scenario(moore, mealy)
        elif choice == "4":
            print(f"\nМур:  {moore.state} -> {moore.get_output()}")
            print(f"Мили: {mealy.state} -> {mealy.OUTPUT.get((mealy.state, '—'), 'Нет действия')}")
            print("(выход Мили зависит от события; показано состояние)")
        elif choice == "5":
            moore.state = "STOP"
            mealy.state = "STOP"
            print("Автоматы сброшены в STOP.")
        elif choice == "6":
            n = input("Сколько событий? (Enter = 10000): ").strip()
            n = int(n) if n.isdigit() else 10_000
            t_moore, t_mealy = compare(n)
            print(f"\n{n} событий: Мур = {t_moore:.5f} с, Мили = {t_mealy:.5f} с")
            if t_moore < t_mealy:
                print("Быстрее Мур.")
            elif t_mealy < t_moore:
                print("Быстрее Мили.")
            else:
                print("Одинаково.")
        elif choice == "7":
            menu_markov()
        else:
            print("Неизвестный пункт меню.")


if __name__ == "__main__":
    main()
