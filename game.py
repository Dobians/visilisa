#КОНСТАНТЫ И ДАННЫЕ
import os
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
FLOORS = [
    {
        'floor': 1,
        'location': 'Склеп Шепотов',
        'boss': 'Чумной Монах',
        'curse_name': 'Проклятье Гнили',
        'curse_desc': 'Первая ошибка в бою отнимает сразу 2 единицы Рассудка',
        'curse_id': 'rot',
        'words': ["АЛТАРЬ", "ЕРЕТИК", "СКЛЕП", "ПРИЗРАК", "ПЕПЕЛ", "КУЛЬТ"]
    },
    {
        'floor': 2,
        'location': 'Башня Пепла',
        'boss': 'Инквизитор',
        'curse_name': 'Слепота',
        'curse_desc': 'Список уже названных букв скрыт. Запоминай сам!',
        'curse_id': 'blind',
        'words': ["КАТАКОМБЫ", "ПРОКЛЯТИЕ", "ИНКВИЗИЦИЯ", "ЧЕРНОКНИЖНИК"]   
    },
    {
        'floor': 3,
        'location': 'Зал Тьмы',
        'boss': 'Пожиратель Слов',
        'curse_name': 'Неутолимый голод',
        'curse_desc': 'Нельзя добить босса гласной буквой - последней должна быть согласная',
        'curse_id': 'hunger',
        'words': ["ИНКВИЗИЦИЯ", "НЕКРОМАНТИЯ", "ЖЕРТВОПРИНОШЕНИЕ", "АПОКАЛИПСИС"],  
    },
]

VOWELS = set("АЕЁИОУЫЭЮЯ")
ALPHABET = set("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")
#КЛАСС Player

class Player:
    def __init__(self, hp = 6, max_hp = 6, ether = 1, shield = bool, candle_used = bool):
        self.hp = hp
        self.max_hp = max_hp
        self.ether = ether
        self.shield = shield
        self.candle_used = candle_used

    def reset_floor(self):
        self.candle_used = False
        self.shield = False

def get_masked_word(word, quessed):
    return "".join([char if char in quessed else "_" for char in word])

def print_ui(player, floor_data, word, guessed, message=""):
    clear_screen()
    print("=" * 55)
    print(f" ЭТАЖ {floor_data['floor']}: {floor_data['location'].upper()}")
    print(f" ВРАГ: {floor_data['boss']}")
    print(
        f" ПРОКЛЯТИЕ [{floor_data['curse_name']}]: {floor_data['curse_desc']}"
    )
    print("=" * 55)

    hearts = "♥ " * player.hp + "♡ " * (player.max_hp - player.hp)
    shield_status = " [ЩИТ АКТИВЕН]" if player.shield else ""
    print(f"\n РАССУДОК: {hearts} ({player.hp}/{player.max_hp}){shield_status}")
    print(f" ЭФИР:     ✦ x{player.ether}")

    print(f"\n ПЕЧАТЬ ВРАГА:   {get_masked_word(word, guessed)}\n")

    if floor_data["curse_id"] == "blind":
        print(" ИСПОЛЬЗОВАННЫЕ БУКВЫ: [СКРЫТО ПРОКЛЯТИЕМ]")
    else:
        used_str = ", ".join(sorted(guessed)) if guessed else "пока нет"
        print(f" ИСПОЛЬЗОВАННЫЕ БУКВЫ: {used_str}")

    print("\n" + "-" * 55)
    print(" РЕЛИКВИИ (введи цифру для использования):")
    candle_state = (
        "Использовано" if player.candle_used else "Готово (1 раз за бой)"
    )
    print(f" [1] Свеча Прозрения — 3 буквы, 1 из них верная ({candle_state})")
    print(f" [2] Кровавый Ритуал — открыть случайную согласную (цена: 1 HP)")
    print(f" [3] Печать Молчания — блок следующей ошибки (цена: 2 Эфира)")
    print("-" * 55)

    if message:
        print(f"\n >> {message}\n")

def play_floor(player, floor_data):
    player.reset_floor()
    word = random.choice(floor_data["words"])
    word_letters = set(word)
    guessed = set()
    first_mistake = True
    message = 'Битва началась! Введи русскую букву или номер реликвии.'

    while player.hp > 0:
        print_ui(player, floor_data, word, guessed, message)
        choice = input(" Твой ход > ").strip().upper()

        if choice == '1':
            if player.candle_used:
                message = 'Свеча уже догорела в этом бою!'
            else:
                remaining = list(word_letters - guessed)
                wrong_pool = list(ALPHABET - word_letters - guessed)
                true_char = random.choice(remaining)
                decoy_chars = random.sample(wrong_pool, min(2, len(wrong_pool)))
                hint_list = [true_char] + decoy_chars
                random.shuffle(hint_list)
                player.candle_used = True
                message = ('Свеча вспыхнула! Одна из этих букв есть в слове: ' f"{', '.join(hint_list)}")
            continue
        elif choice == '2':
            if player.hp <= 1:
                message = 'Слишком мало рассудка для ритуала!'
            else:
                constants = list((word_letters - guessed) - VOWELS)
                if not constants:
                    message = 'В слове не соталось закрытых согласных!'
                else:
                    player.hp -= 1
                    revealed = random.choice(constants)
                    guessed.add(revealed)
                    message = 'Ты принес кровь в жертву (-1HP) и открыл букву'f"{revealed}"
            continue
        elif choice == '3':
            if player.shield:
                message = 'Печать молчания уже защищает тебя!'
            elif player.ether < 2:
                message = 'Недостаточно маны!'
            else:
                player.ether -= 2
                player.shield = True
                message = 'Печать молчания активирована! Следующая ошибка не нанесет урона'
            continue

        if len(choice) != 1 or choice not in ALPHABET:
            message = 'Введи одну русскую букву или цифру 1, 2, 3.' 
            continue

        if choice in guessed:
            message = f'Ты уже назвал букву {choice}!'
            continue

        unopened = word_letters - guessed
        if floor_data['curse_id'] == 'hunger' and len(unopened) == 1 and choice in unopened:
            if choice in VOWELS:
                opened_list = list(guessed & word_letters)
                if opened_list:
                    restored = random.choice(opened_list)
                    guessed.remove(restored)
                    message = f'ПРОКЛЯТИЕ ГОЛОДА! Нельзя добить босса гласной! Он поглотил букву {restored} обратно!'   
                else:
                    message = 'ПРОКЛЯТИЕ ГОЛОДА! Нельзя добить босска гласной!'
                continue
        guessed.add(choice)

        if choice in word_letters:
            count = word.count(choice)
            if count >= 2:
                player.ether += 1
                message = f'КРИТИЧЕСКИЙ УДАР! Буква {choice} встречается {count} раза!'
            else:
                message = f'ТОЧНЫЙ УДАР! Буква {choice} разрушила часть печати!'

            if word_letters.issubset(guessed):
                print_ui(
                    player,
                    floor_data,
                    word,
                    guessed,
                    f'ПЕЧАТЬ РАЗРУШЕНА! {floor_data['boss']} повержен!',
                )        
                input('\n Нажми Enter, чтобы продолжить путь...')
                return True
        else:
            if player.shield:
                player.shield = False
                message = f'Буквы {choice} нет, но Печать Молчания поглотила удар врага!'
            else:
                damage = 1
                if floor_data['curse_id'] == 'rot' and first_mistake:
                    damage = 2
                    first_mistae = False
                    message = f'Промах! Проклятие Гнили усиливает удар врага (-2hp)!'
                else:
                    first_mistake = False
                    message = f'Буквы {choice} нет в имени врага! Ты теряешь 1 единицу Рассудка'
                player.hp -= damage
    return False

def rest_altar(player):
    clear_screen()
    print("=" * 55)
    print(" АЛТАРЬ ПЕРЕДЫШКИ")
    print("=" * 55)
    print(f"\n Текущий Рассудок: {player.hp}/{player.max_hp} | Эфир: {player.ether}")
    print("\n Ты нашел укромный алтарь между этажами. Выбери дар:")
    print(" [1] Помолиться у огня (+2 Рассудка)")
    print(" [2] Собрать пепел (+2 Эфира)")

    while True:
        choice = input("\n Твой выбор > ").strip()
        if choice == "1":
            player.hp = min(player.max_hp, player.hp + 2)
            print(" Твой разум прояснился (+2 HP).")
            break
        elif choice == "2":
            player.ether += 2
            print(" Ты впитал силу пепла (+2 Эфира).")
            break
        else:
            print(" Введи 1 или 2.")
    input("\n Нажми Enter, чтобы спуститься глубже...")


def main():
    player = Player()

    for i, floor_data in enumerate(FLOORS):
        survived = play_floor(player, floor_data)
        if not survived:
            clear_screen()
            print("=" * 55)
            print(" ТВОЙ РАЗУМ ПОМУТНЕЛ... ИГРА ОКОНЧЕНА")
            print(f" Тебя одолел: {floor_data['boss']}")
            print("=" * 55)
            return

        if i < len(FLOORS) - 1:
            rest_altar(player)

    clear_screen()
    print("=" * 55)
    print(" ПОБЕДА! ТЫ ИЗГНАЛ ТЬМУ ИЗ ГРИМУАРА ПЕПЛА!")
    print(f" Оставшийся Рассудок: {player.hp}/{player.max_hp}")
    print("=" * 55)


if __name__ == "__main__":
    main()               