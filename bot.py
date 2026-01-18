"""
🧝‍♂️ Эльф Джун - Telegram Secret Santa Bot 🎁
Junior-разработчик из мастерской Санты!
Первый раз деплою жеребьёвку в прод... Волнуюсь! 😅
"""

import os
import json
import random
import logging
from typing import Dict, List, Set, Tuple, Optional
from dotenv import load_dotenv
from telegram import Update, User, ChatMember, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ChatMemberHandler,
)
from telegram.constants import ChatType

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Файл для хранения данных
DATA_FILE = 'santa_data.json'

# ID админа (владельца бота) - получается из .env
ADMIN_USER_ID = os.getenv('ADMIN_USER_ID')


class SantaBot:
    """
    Класс для управления ботом Тайного Санты
    Backend logic для Эльфа Джуна 🧝‍♂️
    """
    
    def __init__(self):
        self.data = self.load_data()
    
    def load_data(self) -> dict:
        """Загрузка данных из файла"""
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_data(self):
        """Сохранение данных в файл"""
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def get_chat_data(self, chat_id: str) -> dict:
        """Получение данных чата"""
        if chat_id not in self.data:
            self.data[chat_id] = {
                'rules': [],  # Список правил: [(user_id1, user_id2), ...]
                'participants': {},  # {user_id: username}
                'registered': {},  # {user_id: username} - кто написал /start
                'assignments': {},  # {giver_id: receiver_id}
                'game_active': False,
                'expected_count': 0,  # Ожидаемое количество участников
                'all_registered_notified': False,  # Уведомление о полной регистрации
                'admin_approved': False  # Одобрение админа на жеребьёвку
            }
        return self.data[chat_id]
    
    def register_user(self, chat_id: str, user_id: int, username: str):
        """Регистрация пользователя (написал /start)"""
        chat_data = self.get_chat_data(chat_id)
        if 'registered' not in chat_data:
            chat_data['registered'] = {}
        chat_data['registered'][user_id] = username
        self.save_data()
    
    def get_registered_count(self, chat_id: str) -> int:
        """Получить количество зарегистрированных"""
        chat_data = self.get_chat_data(chat_id)
        return len(chat_data.get('registered', {}))
    
    def get_expected_count(self, chat_id: str) -> int:
        """Получить ожидаемое количество участников"""
        chat_data = self.get_chat_data(chat_id)
        return chat_data.get('expected_count', 0)
    
    def add_exclusion_rule(self, chat_id: str, user_id1: int, user_id2: int):
        """Добавление правила исключения"""
        chat_data = self.get_chat_data(chat_id)
        rule = tuple(sorted([user_id1, user_id2]))
        if rule not in chat_data['rules']:
            chat_data['rules'].append(list(rule))
            self.save_data()
            return True
        return False
    
    def remove_exclusion_rule(self, chat_id: str, user_id1: int, user_id2: int):
        """Удаление правила исключения"""
        chat_data = self.get_chat_data(chat_id)
        rule = list(sorted([user_id1, user_id2]))
        if rule in chat_data['rules']:
            chat_data['rules'].remove(rule)
            self.save_data()
            return True
        return False
    
    def can_gift(self, giver_id: int, receiver_id: int, chat_id: str) -> bool:
        """Проверка, может ли giver дарить подарок receiver"""
        if giver_id == receiver_id:
            return False
        
        chat_data = self.get_chat_data(chat_id)
        rule = tuple(sorted([giver_id, receiver_id]))
        
        for excluded_rule in chat_data['rules']:
            if tuple(sorted(excluded_rule)) == rule:
                return False
        return True
    
    def find_valid_assignment(self, participants: List[int], chat_id: str) -> Optional[Dict[int, int]]:
        """
        Поиск валидного распределения подарков
        Используем алгоритм поиска с возвратом (backtracking)
        
        Эльф Джун: "Это самый сложный алгоритм, который я писал! 🤓"
        """
        n = len(participants)
        if n < 2:
            return None
        
        # Создаем граф возможных дарителей
        graph = {p: [] for p in participants}
        for giver in participants:
            for receiver in participants:
                if self.can_gift(giver, receiver, chat_id):
                    graph[giver].append(receiver)
        
        # Проверяем, что у каждого есть хотя бы один возможный получатель
        for giver, receivers in graph.items():
            if not receivers:
                return None
        
        # Пробуем найти валидное распределение (максимум 1000 попыток)
        for attempt in range(1000):
            assignment = {}
            available = participants.copy()
            
            shuffled_givers = participants.copy()
            random.shuffle(shuffled_givers)
            
            success = self._backtrack_assignment(
                shuffled_givers, 0, assignment, available, graph
            )
            
            if success and len(assignment) == n:
                # Проверяем, что каждый получает подарок
                receivers = set(assignment.values())
                if len(receivers) == n:
                    return assignment
        
        return None
    
    def _backtrack_assignment(
        self,
        givers: List[int],
        index: int,
        assignment: Dict[int, int],
        available: List[int],
        graph: Dict[int, List[int]]
    ) -> bool:
        """Рекурсивный поиск с возвратом"""
        if index == len(givers):
            return len(assignment) == len(givers)
        
        giver = givers[index]
        possible_receivers = [r for r in graph[giver] if r in available]
        random.shuffle(possible_receivers)
        
        for receiver in possible_receivers:
            assignment[giver] = receiver
            available.remove(receiver)
            
            if self._backtrack_assignment(givers, index + 1, assignment, available, graph):
                return True
            
            # Откат
            del assignment[giver]
            available.append(receiver)
        
        return False


# Создаем экземпляр бота
santa_bot = SantaBot()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    chat = update.effective_chat
    
    # Если в личке - регистрируем в конкретном чате (через deep linking)
    if chat.type == ChatType.PRIVATE:
        # Проверяем, есть ли параметр chat_id в команде
        if context.args and len(context.args) > 0:
            target_chat_id = context.args[0]
            
            # Проверяем, что такая игра существует и активна
            chat_data = santa_bot.get_chat_data(target_chat_id)
            if chat_data.get('game_active'):
                # Используем @username если есть, иначе first_name
                display_name = f"@{user.username}" if user.username else user.first_name
                santa_bot.register_user(target_chat_id, user.id, display_name)
                
                welcome_message = f"""
Отлично, {user.first_name}! ✅

Ты зарегистрирован для игры в Тайного Санту!

Теперь я смогу отправить тебе результат жеребьевки в личное сообщение.

Жди, когда в вашей группе запустят команду /draw - я сразу пришлю тебе имя человека, кому нужно подарить подарок! 🎁

_— Эльф Джун 🧝‍♂️_
"""
                
                await update.message.reply_text(welcome_message, parse_mode='Markdown')
                
                # Проверяем, может быть все уже зарегистрировались
                await check_all_registered(context, target_chat_id)
            else:
                await update.message.reply_text(
                    "Игра в этом чате не найдена или не активна.\n\n"
                    "Попросите администратора запустить /santa_start в группе."
                )
        else:
            # Если нет параметра - показываем общую информацию
            welcome_message = f"""
Привет, {user.first_name}! Я - **Эльф Джун** 🧝‍♂️

Помощник Санты. Помогаю организовать игру в Тайного Санту!

**Чтобы зарегистрироваться:**
1. Убедись, что в твоей группе запущена команда /santa_start
2. В группе появится специальная ссылка для регистрации
3. Нажми на неё или скопируй и отправь мне

Или просто жди, когда администратор группы запустит жеребьевку!

_— Эльф Джун 🧝‍♂️_
"""
            await update.message.reply_text(welcome_message, parse_mode='Markdown')
    else:
        # Если в группе - полная информация
        welcome_message = f"""
Привет! Я - **Эльф Джун** 🧝‍♂️

Помощник Санты из мастерской. Помогу организовать игру в Тайного Санту!

**Как работает:**
• Добавь меня в групповой чат
• Напиши /santa_start чтобы начать
• Я распределю подарки и отправлю каждому в личку

**Команды в группе:**
/santa_start - Начать игру
/draw - Провести жеребьёвку
/status - Проверить кто зарегистрировался
/help - Подробная справка

Важно: все участники должны написать мне /start в личку, иначе не смогу отправить результат!
"""
        
        await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def check_all_registered(context: ContextTypes.DEFAULT_TYPE, chat_id: str):
    """Проверить, все ли зарегистрировались, и оповестить"""
    chat_data = santa_bot.get_chat_data(chat_id)
    registered = len(chat_data.get('registered', {}))
    expected = chat_data.get('expected_count', 0)
    
    if expected > 0 and registered >= expected and not chat_data.get('all_registered_notified'):
        # Помечаем, что уже отправили уведомление
        chat_data['all_registered_notified'] = True
        santa_bot.save_data()
        
        try:
            # Уведомление в группу
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"**Все участники зарегистрировались!** ✅\n\n"
                     f"Зарегистрировано: {registered} из {expected}\n\n"
                     f"Список отправлен тимлиду на согласование...\n"
                     f"Скоро вернусь с новостями! 🎁",
                parse_mode='Markdown'
            )
            
            # Уведомление админу в личку
            if ADMIN_USER_ID:
                # Форматируем список с ID
                registered_list = "\n".join([
                    f"• {name} (ID: `{user_id}`)" 
                    for user_id, name in chat_data.get('registered', {}).items()
                ])
                
                await context.bot.send_message(
                    chat_id=int(ADMIN_USER_ID),
                    text=f"**Все участники зарегистрировались!** ✅\n\n"
                         f"**ID чата:** `{chat_id}`\n"
                         f"Зарегистрировано: {registered}\n\n"
                         f"**Список участников:**\n{registered_list}\n\n"
                         f"**Что делать дальше:**\n\n"
                         f"**Шаг 1 (необязательно): Задать правила**\n"
                         f"Если есть пары, которые не должны дарить друг другу:\n"
                         f"`/add_rule {chat_id} ID1 ID2`\n\n"
                         f"Посмотреть правила: `/show_rules {chat_id}`\n\n"
                         f"**Шаг 2 (обязательно): Одобрить жеребьёвку**\n"
                         f"Когда всё готово (правила заданы или не нужны):\n"
                         f"`/approve {chat_id}`\n\n"
                         f"После одобрения в группе можно будет запустить `/draw`",
                    parse_mode='Markdown'
                )
        except Exception as e:
            logger.error(f"Failed to send notification: {e}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = """
**Как играть:**

**Подготовка:**
1. Добавьте бота в групповой чат
2. Сделайте бота администратором
3. Каждый участник пишет боту /start в личку

**Команды в группе:**
/santa_start - Начать игру
/status - Проверить кто зарегистрировался
/draw - Провести жеребьевку
/reset - Начать заново

**Важно:**
• Без /start в личке бот не сможет отправить результат
• Минимум 3 участника для игры
• Бот должен быть администратором группы
"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def santa_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало игры в Тайного Санту"""
    chat = update.effective_chat
    
    if chat.type == ChatType.PRIVATE:
        await update.message.reply_text(
            "🧝‍♂️ Эмм... эта команда только для групповых чатов! 📚\n\n"
            "Добавь меня в группу, там и запустим! 🚀\n"
            "(в личке не работает, я проверял в документации)"
        )
        return
    
    chat_id = str(chat.id)
    chat_data = santa_bot.get_chat_data(chat_id)
    
    # Получаем список участников чата
    try:
        member_count = await chat.get_member_count()
        expected_participants = member_count - 1  # Минус бот
        
        chat_data['participants'] = {}
        chat_data['registered'] = {}
        chat_data['game_active'] = True
        chat_data['assignments'] = {}
        chat_data['expected_count'] = expected_participants
        chat_data['all_registered_notified'] = False
        chat_data['admin_approved'] = False  # Сброс одобрения
        santa_bot.save_data()
        
        # Получаем username бота для ссылки
        bot_info = await context.bot.get_me()
        bot_username = bot_info.username
        
        # Создаём ссылку для регистрации с deep linking
        registration_link = f"https://t.me/{bot_username}?start={chat_id}"
        
        # Создаём inline-кнопку для регистрации
        keyboard = [
            [InlineKeyboardButton("✅ Зарегистрироваться", url=registration_link)]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"Привет! Я Эльф Джун 🧝‍♂️\n\n"
            f"Я помощник Санты, помогу вам организовать игру в Тайного Санту!\n\n"
            f"**Как это работает:**\n"
            f"Я случайно распределю между вами, кто кому дарит подарок. "
            f"Каждый получит имя своего получателя в личное сообщение, так что всё останется в тайне!\n\n"
            f"**Участников в чате:** примерно {expected_participants}\n\n"
            f"**Что делать дальше:**\n"
            f"1. Каждый участник нажимает кнопку ниже и регистрируется\n"
            f"2. Проверить статус: /status\n"
            f"3. Когда все зарегистрируются - я отправлю список тимлиду на согласование\n"
            f"4. После согласования → команда /draw\n"
            f"5. Я распределю подарки и отправлю каждому секретное сообщение!\n\n"
            f"⚠️ Важно: без регистрации я не смогу отправить вам результат.\n\n"
            f"*Первый раз провожу такую игру, немного волнуюсь, но постараюсь всё сделать правильно!*",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
    except Exception as e:
        logger.error(f"Error in santa_start: {e}")
        await update.message.reply_text(
            f"Ошибка: {str(e)[:100]}\n\n"
            "Убедитесь, что бот - администратор группы."
        )


async def add_rule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавление правила исключения (только для админа в личке)"""
    chat = update.effective_chat
    user = update.effective_user
    
    # Проверка: только в личке
    if chat.type != ChatType.PRIVATE:
        # В группе не показываем, что команда существует
        return
    
    # Проверка: только админ
    if ADMIN_USER_ID and str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return
    
    if len(context.args) < 3:
        await update.message.reply_text(
            "**Формат:**\n"
            "`/add_rule CHAT_ID user_id1 user_id2`\n\n"
            "Пример: `/add_rule -1001234567890 123456789 987654321`\n\n"
            "Запретит этим двум пользователям дарить подарки друг другу.\n"
            "CHAT_ID можно узнать, добавив бота в группу.",
            parse_mode='Markdown'
        )
        return
    
    # Получаем параметры: chat_id, user_id1, user_id2
    try:
        target_chat_id = context.args[0]
        user1_id = int(context.args[1])
        user2_id = int(context.args[2])
    except (ValueError, IndexError):
        await update.message.reply_text(
            "Ошибка формата. Используйте:\n"
            "`/add_rule CHAT_ID user_id1 user_id2`",
            parse_mode='Markdown'
        )
        return
    
    if santa_bot.add_exclusion_rule(target_chat_id, user1_id, user2_id):
        await update.message.reply_text(
            f"✅ Правило добавлено!\n\n"
            f"Пользователи {user1_id} и {user2_id} не смогут дарить подарки друг другу.\n\n"
            f"Посмотреть все: /show_rules {target_chat_id}",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            f"Такое правило уже существует.\n\n"
            f"Все правила: /show_rules {target_chat_id}"
        )


async def show_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать все правила (только для админа в личке)"""
    chat = update.effective_chat
    user = update.effective_user
    
    # Только в личке
    if chat.type != ChatType.PRIVATE:
        return
    
    # Только админ
    if ADMIN_USER_ID and str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return
    
    # Нужен CHAT_ID
    if len(context.args) < 1:
        await update.message.reply_text(
            "Укажите CHAT_ID:\n"
            "`/show_rules CHAT_ID`",
            parse_mode='Markdown'
        )
        return
    
    chat_id = context.args[0]
    chat_data = santa_bot.get_chat_data(chat_id)
    
    if not chat_data['rules']:
        # Показываем список участников для удобства
        registered = chat_data.get('registered', {})
        if registered:
            participant_list = "\n".join([f"• {name} (ID: `{uid}`)" for uid, name in registered.items()])
            await update.message.reply_text(
                f"Правил для чата `{chat_id}` пока нет.\n\n"
                f"**Участники:**\n{participant_list}\n\n"
                f"Добавить правило:\n"
                f"`/add_rule {chat_id} ID1 ID2`",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"Правил для чата `{chat_id}` пока нет.\n\n"
                f"Добавить: `/add_rule {chat_id} user_id1 user_id2`",
                parse_mode='Markdown'
            )
        return
    
    # Показываем правила с именами если возможно
    registered = chat_data.get('registered', {})
    rules_text = f"**Правила для чата** `{chat_id}`**:**\n\n"
    rules_text += "**Запрещенные пары:**\n"
    
    for i, rule in enumerate(chat_data['rules'], 1):
        user1_id = rule[0]
        user2_id = rule[1]
        user1_name = registered.get(user1_id, f"ID {user1_id}")
        user2_name = registered.get(user2_id, f"ID {user2_id}")
        rules_text += f"{i}. {user1_name} ↔️ {user2_name}\n"
        rules_text += f"   (`{user1_id}` ↔️ `{user2_id}`)\n\n"
    
    rules_text += f"Удалить: `/remove_rule {chat_id} ID1 ID2`"
    
    await update.message.reply_text(rules_text, parse_mode='Markdown')


async def remove_rule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удаление правила исключения (только для админа в личке)"""
    chat = update.effective_chat
    user = update.effective_user
    
    # Только в личке
    if chat.type != ChatType.PRIVATE:
        return
    
    # Только админ
    if ADMIN_USER_ID and str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return
    
    if len(context.args) < 3:
        await update.message.reply_text(
            "**Формат:**\n"
            "`/remove_rule CHAT_ID user_id1 user_id2`",
            parse_mode='Markdown'
        )
        return
    
    try:
        target_chat_id = context.args[0]
        user1_id = int(context.args[1])
        user2_id = int(context.args[2])
    except (ValueError, IndexError):
        await update.message.reply_text(
            "Ошибка формата. Используйте:\n"
            "`/remove_rule CHAT_ID user_id1 user_id2`",
            parse_mode='Markdown'
        )
        return
    
    if santa_bot.remove_exclusion_rule(target_chat_id, user1_id, user2_id):
        await update.message.reply_text(
            f"✅ Правило удалено!\n\n"
            f"Теперь {user1_id} и {user2_id} могут дарить подарки друг другу.\n\n"
            f"Список: /show_rules {target_chat_id}",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            f"Такого правила не существует.\n\n"
            f"Проверить: /show_rules {target_chat_id}"
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Проверить статус регистрации участников"""
    chat = update.effective_chat
    
    if chat.type == ChatType.PRIVATE:
        await update.message.reply_text("Эта команда работает только в групповых чатах!")
        return
    
    chat_id = str(chat.id)
    chat_data = santa_bot.get_chat_data(chat_id)
    
    if not chat_data.get('game_active'):
        await update.message.reply_text("Игра еще не началась. Используйте /santa_start")
        return
    
    registered = chat_data.get('registered', {})
    expected = chat_data.get('expected_count', 0)
    
    if not registered:
        await update.message.reply_text(
            f"**Статус регистрации:** 0/{expected} ⏳\n\n"
            f"Пока никто не зарегистрировался!\n\n"
            f"Все участники должны написать боту /start в личку.",
            parse_mode='Markdown'
        )
        return
    
    registered_names = "\n".join([f"✅ {name}" for name in registered.values()])
    
    if len(registered) >= expected:
        # Все зарегистрированы
        await update.message.reply_text(
            f"**Все большие молодцы!** 🎉\n\n"
            f"Зарегистрировано: {len(registered)}/{expected}\n\n"
            f"{registered_names}\n\n"
            f"Список на ревью у тимлида 👔\n"
            f"Согласуем, кто себя вёл хорошо, а кто плохо... \n\n"
            f"Скоро вернусь с новостями после согласования! ⏳",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            f"**Статус регистрации:** {len(registered)}/{expected} ⏳\n\n"
            f"Зарегистрировались:\n{registered_names}\n\n"
            f"Ждём остальных! Поторопитесь, подарки разберут! 🎁\n\n"
            f"Все должны нажать кнопку регистрации.",
            parse_mode='Markdown'
        )


async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Провести жеребьевку Тайного Санты"""
    chat = update.effective_chat
    user = update.effective_user
    
    if chat.type == ChatType.PRIVATE:
        await update.message.reply_text("Эта команда работает только в групповых чатах!")
        return
    
    chat_id = str(chat.id)
    chat_data = santa_bot.get_chat_data(chat_id)
    
    if not chat_data.get('game_active'):
        await update.message.reply_text("Сначала нужно начать игру командой /santa_start")
        return
    
    # Проверка одобрения админа
    if not chat_data.get('admin_approved'):
        await update.message.reply_text(
            "**Ещё рано!** ⏳\n\n"
            "Не все подписи собраны...\n"
            "Список участников на согласовании у тимлида 👔\n\n"
            "Ждём одобрения, скоро вернусь с новостями! 📋",
            parse_mode='Markdown'
        )
        return
    
    await update.message.reply_text("Начинаю жеребьёвку... Собираю участников.")
    
    # Получаем список зарегистрированных участников
    registered = chat_data.get('registered', {})
    participants = list(registered.keys())
    participant_names = registered
    
    try:
        
        if len(participants) < 3:
            await update.message.reply_text(
                f"Участников слишком мало: {len(participants)}\n\n"
                "Для игры нужно минимум 3 человека. Позовите ещё друзей!"
            )
            return
        
        # Пытаемся найти валидное распределение
        await update.message.reply_text(
            f"Участников: {len(participants)}\nРаспределяю подарки..."
        )
        
        assignments = santa_bot.find_valid_assignment(participants, chat_id)
        
        if not assignments:
            await update.message.reply_text(
                "**Ой... Кажется, я уронил прод...** 😰\n\n"
                "Алгоритм не смог распределить подарки...\n"
                "Побежал за помощью к старшему разработчику! 🏃‍♂️\n\n"
                "Попробуйте запустить заново: /reset\n\n"
                "_— Эльф Джун (извиняющийся джуниор)_",
                parse_mode='Markdown'
            )
            return
        
        # Сохраняем распределение
        chat_data['assignments'] = {str(k): v for k, v in assignments.items()}
        santa_bot.save_data()
        
        await update.message.reply_text("Подарки распределены! Отправляю секретные сообщения...")
        
        # Отправляем личные сообщения
        success_count = 0
        failed_users = []
        
        for giver_id, receiver_id in assignments.items():
            try:
                giver_name = participant_names.get(giver_id, "Участник")
                receiver_name = participant_names.get(receiver_id, "Участник")
                
                secret_message = (
                    f"🎁 **Секретное сообщение от Тайного Санты!**\n\n"
                    f"Привет, {giver_name}!\n\n"
                    f"Жеребьёвка проведена! Твоя задача:\n\n"
                    f"→ Подарить подарок: **{receiver_name}**\n\n"
                    f"Это секрет! Никому не говори 🤫\n\n"
                    f"Удачи, Тайный Санта! 🎄\n\n"
                    f"_— Эльф Джун 🧝‍♂️_"
                )
                
                await context.bot.send_message(
                    chat_id=giver_id,
                    text=secret_message,
                    parse_mode='Markdown'
                )
                success_count += 1
                
            except Exception as e:
                logger.error(f"Failed to send message to {giver_id}: {e}")
                failed_users.append(giver_name)
        
        # Итоговое сообщение
        if failed_users:
            await update.message.reply_text(
                f"**Частично готово**\n\n"
                f"Отправлено: {success_count}\n"
                f"Не получили: {len(failed_users)}\n\n"
                f"Не получили сообщение:\n" + 
                "\n".join(f"• {name}" for name in failed_users) +
                "\n\nПричина: они не написали мне /start в личке.\n\n"
                "Попросите их написать боту /start, затем повторите /draw",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"**Готово!** 🎉\n\n"
                f"Все {success_count} участников получили свои задания!\n"
                f"Каждый знает, кому дарить подарок.\n\n"
                f"Счастливых праздников! 🎄"
            )
        
    except Exception as e:
        logger.error(f"Error in draw: {e}")
        await update.message.reply_text(
            f"Произошла ошибка: {str(e)[:100]}\n\n"
            "Убедитесь, что бот - администратор группы."
        )


async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Одобрить начало жеребьёвки (только для админа)"""
    user = update.effective_user
    chat = update.effective_chat
    
    # Только админ и только в личке
    if chat.type != ChatType.PRIVATE:
        return  # Молча игнорируем в группах
    
    if not ADMIN_USER_ID or str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return
    
    # Проверяем аргументы
    if not context.args or len(context.args) < 1:
        await update.message.reply_text(
            "**Использование:**\n"
            "`/approve CHAT_ID`\n\n"
            "CHAT_ID - ID чата из уведомления",
            parse_mode='Markdown'
        )
        return
    
    chat_id = context.args[0]
    chat_data = santa_bot.get_chat_data(chat_id)
    
    if not chat_data.get('game_active'):
        await update.message.reply_text(
            f"Игра в чате `{chat_id}` не активна.\n\n"
            "Сначала нужно запустить /santa_start в группе.",
            parse_mode='Markdown'
        )
        return
    
    # Одобряем жеребьёвку
    chat_data['admin_approved'] = True
    santa_bot.save_data()
    
    await update.message.reply_text(
        "**✅ Жеребьёвка одобрена!**\n\n"
        f"Чат: `{chat_id}`\n\n"
        "Теперь в группе можно запустить:\n"
        "`/draw`",
        parse_mode='Markdown'
    )
    
    # Уведомление в группу
    try:
        await context.bot.send_message(
            chat_id=chat_id,
            text="**Список согласован!** ✅\n\n"
                 "Тимлид подписал документы! 👔✍️\n\n"
                 "Теперь можно запускать жеребьёвку:\n"
                 "`/draw`",
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Failed to send approval notification to group: {e}")


async def test_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавить фейковых участников для тестирования (только для админа)"""
    user = update.effective_user
    chat = update.effective_chat
    
    # Только админ в группе
    if chat.type == ChatType.PRIVATE:
        await update.message.reply_text("Эта команда работает только в групповых чатах!")
        return
    
    if not ADMIN_USER_ID or str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("У вас нет доступа к этой команде.")
        return
    
    chat_id = str(chat.id)
    chat_data = santa_bot.get_chat_data(chat_id)
    
    if not chat_data.get('game_active'):
        await update.message.reply_text("Сначала запустите игру командой /santa_start")
        return
    
    # Создаем фейковых участников
    fake_users = [
        (100001, "@test_user1"),
        (100002, "@test_user2"),
        (100003, "@test_user3"),
        (100004, "@test_user4"),
        (100005, "@test_user5"),
    ]
    
    # Сколько добавить?
    count = 3  # По умолчанию 3
    if context.args and context.args[0].isdigit():
        count = min(int(context.args[0]), 5)  # Максимум 5
    
    for i in range(count):
        user_id, username = fake_users[i]
        santa_bot.register_user(chat_id, user_id, username)
    
    await update.message.reply_text(
        f"**✅ Тестовый режим**\n\n"
        f"Добавлено {count} фейковых участников:\n" +
        "\n".join([f"• {fake_users[i][1]}" for i in range(count)]) +
        f"\n\nТеперь проверьте: /status\n\n"
        f"⚠️ **Важно:** Эти пользователи не получат личные сообщения!\n"
        f"Это только для тестирования алгоритма распределения.",
        parse_mode='Markdown'
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сброс игры"""
    chat = update.effective_chat
    
    if chat.type == ChatType.PRIVATE:
        await update.message.reply_text("Только в групповых чатах!")
        return
    
    chat_id = str(chat.id)
    
    if chat_id in santa_bot.data:
        del santa_bot.data[chat_id]
        santa_bot.save_data()
    
    await update.message.reply_text(
        "**Игра сброшена!**\n\n"
        "Все данные удалены. Можно начать заново: /santa_start"
    )


BOT_USERNAME = None  # Глобальная переменная для хранения username бота


def main():
    """Запуск бота"""
    global BOT_USERNAME
    
    # Получаем токен
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in .env file!")
        print("❌ ОШИБКА: Не найден TELEGRAM_BOT_TOKEN в файле .env!")
        print("Пожалуйста, создайте файл .env и добавьте туда токен бота.")
        return
    
    # Создаем приложение
    application = Application.builder().token(token).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("santa_start", santa_start))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("add_rule", add_rule))
    application.add_handler(CommandHandler("show_rules", show_rules))
    application.add_handler(CommandHandler("remove_rule", remove_rule))
    application.add_handler(CommandHandler("approve", approve))
    application.add_handler(CommandHandler("draw", draw))
    application.add_handler(CommandHandler("reset", reset))
    
    # Запускаем бота
    print("🧝‍♂️ Эльф Джун запущен! 🎄")
    print("Junior Developer готов к работе!")
    print("Нажмите Ctrl+C для остановки.")
    print("(надеюсь, ничего не сломается... 🤞)")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
