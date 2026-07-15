import os

import telebot
from telebot.types import Message, CallbackQuery
from parser_universitites_ballov import b # TODO: ЗАМЕНА b НА ДР. МАССИВ. 
 

import database

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)


def generate_event_info(event: database.Event) -> str:
    message_text = f'Информация о выбранном мероприятии:\n' \
                   f'🏷️ Название мероприятия: *{telebot.formatting.escape_markdown(event.name)}*\n' \
                   f'📜 Описание мероприятия: *{telebot.formatting.escape_markdown(event.description)}*\n' \
                   f'📆 Дата проведения: *{telebot.formatting.escape_markdown(event.date.strftime("%d.%m.%Y"))}*\n'
    if event.points == 0:
        message_text += f'📈 Количество баллов: *не определено*'
    else:
        message_text += f'📈 Количество баллов: *{event.points}*'
    if event.university_id is not None:
        university_name = database.find_university_by_id(event.university_id).name
        message_text += f'\n🎓 Университет: *{telebot.formatting.escape_markdown(university_name)}*'

    return message_text


def favourite_worker(event_id: int, user_id: int, message_chat_id: int,
                     message_id: int, back_button: bool, command_type: int):
    keyboard = telebot.types.InlineKeyboardMarkup()
    event = database.get_event(event_id)
    if not database.is_favourite_event(event_id, user_id):
        keyboard.add(telebot.types.InlineKeyboardButton('❤️ Добавить мероприятие в избранное',
                                                        callback_data=f'favourite_{event.id}_{command_type}'))
    else:
        keyboard.add(telebot.types.InlineKeyboardButton('➖ Удалить мероприятие из избранного',
                                                        callback_data=f'remove_from_favourite_{event_id}_{command_type}'))
    if back_button:
        keyboard.add(telebot.types.InlineKeyboardButton('🔙 Назад',
                                                        callback_data=f'back_{event.theme.value}_{command_type}'))
    bot.edit_message_text(generate_event_info(event), chat_id=message_chat_id, message_id=message_id,
                          parse_mode='MarkdownV2', reply_markup=keyboard)


def send_events(event_theme: database.EventTheme, message_chat_id: int, message_id: int):
    keyboard = telebot.types.InlineKeyboardMarkup()
    events = database.get_events_by_theme(event_theme)
    events.sort(key=lambda x: x.points)
    if len(events) == 0:
        bot.edit_message_text('⛔️ По Вашему запросу не было найдено ни одного мероприятия.',
                              chat_id=message_chat_id, message_id=message_id)
    else:
        for event in events:
            keyboard.add(telebot.types.InlineKeyboardButton(event.name, callback_data=f'event_{event.id}'))

        keyboard.add(telebot.types.InlineKeyboardButton('🔙 Назад',
                                                        callback_data=f'back_{event_theme.value}_2'))
        bot.edit_message_text('🎭 Выберите интересующее мероприятие (отсортированы по возрастанию баллов):',
                              chat_id=message_chat_id, message_id=message_id, reply_markup=keyboard)


def start_worker(message_chat_id: int, edit_message: bool, message_id: int):
    keyboard = telebot.types.InlineKeyboardMarkup()
    for theme in database.EventTheme.values():
        keyboard.add(
            telebot.types.InlineKeyboardButton(theme.readable_name(), callback_data=f'event_theme_{theme.value}'))
    if not edit_message:
        bot.send_message(message_chat_id, '🎟️ Пожалуйста, выберите интересующий Вас вид мероприятия:',
                         reply_markup=keyboard)
    else:
        bot.edit_message_text('🎟️ Пожалуйста, выберите интересующий Вас вид мероприятия:',
                              chat_id=message_chat_id, message_id=message_id, reply_markup=keyboard)


def favourites_worker(user_id: int, chat_id: int, message_id: int, edit: bool):
    favourites = database.get_favourite_events(user_id)
    keyboard = telebot.types.InlineKeyboardMarkup()


    if len(favourites) == 0:
        if not edit:
            bot.send_message(chat_id, '⛔️ По Вашему запросу не было найдено ни одного мероприятия.')
        else:
            bot.edit_message_text('⛔️ По Вашему запросу не было найдено ни одного мероприятия.', chat_id, message_id)
        return

    for index, favourite in enumerate(favourites):
        favourite_message = f'{favourite.name}'
        if favourite.university_id is not None:
            university_name = database.find_university_by_id(favourite.university_id).name
            favourite_message += f' от {university_name}'
        keyboard.add(telebot.types.InlineKeyboardButton(favourite_message, callback_data=f'favourites_{favourite.id}'))

    if not edit:
        bot.send_message(chat_id,
                         'Пожалуйста, выберите мероприятие, про которое хотите посмотреть подробную информацию:',
                         parse_mode='MarkdownV2', reply_markup=keyboard)
    else:
        bot.edit_message_text('Пожалуйста, выберите мероприятие, про которое хотите посмотреть подробную информацию:',
                              chat_id=chat_id, message_id=message_id, reply_markup=keyboard,
                              parse_mode='MarkdownV2')


@bot.message_handler(commands=['start'])
def send_start(message: Message):
    start_worker(message.chat.id, False, message.id)

@bot.message_handler(commands=['start_2'])
def send_start(message: Message):
    start_worker(message.chat.id, False, message.id)


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call: CallbackQuery):
    if call.data.startswith('event_theme_'):
        send_events(database.EventTheme.theme_from_id(int(call.data.replace('event_theme_', ''))),
                    call.message.chat.id, call.message.id)
    elif call.data.startswith('event_'):
        event_id = int(call.data.replace('event_', ''))
        favourite_worker(event_id, call.from_user.id, call.message.chat.id, call.message.id, True, 0)
    elif call.data.startswith('favourite_'):
        event_id, command_type = map(int, call.data.replace('favourite_', '').split('_'))
        database.favourite_event(call.from_user.id, event_id)
        keyboard = telebot.types.InlineKeyboardMarkup()
        keyboard.add(telebot.types.InlineKeyboardButton('➖ Удалить мероприятие из избранного',
                                                        callback_data=f'remove_from_favourite_{event_id}_{command_type}'))
        keyboard.add(telebot.types.InlineKeyboardButton('🔙 Назад',
                                                        callback_data=f'back_{database.get_event(event_id).theme.value}_{command_type}'))
        bot.edit_message_reply_markup(chat_id=call.message.chat.id, message_id=call.message.id, reply_markup=keyboard)
    elif call.data.startswith('remove_from_favourite_'):
        event_id, command_type = map(int, call.data.replace('remove_from_favourite_', '').split('_'))
        database.unfavourite_event(call.from_user.id, event_id)
        keyboard = telebot.types.InlineKeyboardMarkup()
        keyboard.add(telebot.types.InlineKeyboardButton('❤️ Добавить мероприятие в избранное',
                                                        callback_data=f'favourite_{event_id}_{command_type}'))
        keyboard.add(telebot.types.InlineKeyboardButton('🔙 Назад',
                                                        callback_data=f'back_{database.get_event(event_id).theme.value}_{command_type}'))
        bot.edit_message_reply_markup(chat_id=call.message.chat.id, message_id=call.message.id, reply_markup=keyboard)
    elif call.data.startswith('favourites_'):
        event_id = int(call.data.replace('favourites_', ''))
        favourite_worker(event_id, call.from_user.id, call.message.chat.id, call.message.id, True, 1)
    elif call.data.startswith('back_'):
        event_theme, command_type = call.data.replace('back_', '').split('_')
        if int(command_type) == 0:
            send_events(database.EventTheme.theme_from_id(int(event_theme)), call.message.chat.id, call.message.id)
        elif int(command_type) == 1:
            favourites_worker(call.from_user.id, call.message.chat.id, call.message.id, True)
        elif int(command_type) == 2:
            start_worker(call.message.chat.id, True, call.message.id)
    elif call.data.startswith('university_'):
        university = database.find_university_by_id(int(call.data.replace('university_', '')))
        university_worker(university.name, call.message.chat.id, call.message.id, True)
    # # ----------------------------------------------------
    # if call.data.startswith(f'university2_'):
    #     for key in b:
    #         send_events(f'{key} \n {" ".join(b[key])}', call.message_chat_id, call.message_id)
    #         university_worker(university.name, call.message.chat.id, call.message.id, True)
    # # ----------------------------------------------------


@bot.message_handler(commands=['favourites'])
def send_favourites(message: Message):
    favourites_worker(message.from_user.id, message.chat.id, message.id, False)


def university_worker(university_name: str, message_chat_id: int, message_id: int, edit: bool):
    university = database.find_university_by_name(university_name)

    if not university:
        return bot.send_message(message_chat_id, '⛔️ Указёанный Вами университет не найден.')

    if not edit:
        bot.send_message(message_chat_id, f'Информация про *{telebot.formatting.escape_markdown(university.name)}*:\n'
                                          f'📝 Дополнительные баллы за сочинение: *{university.essay}*\n'
                                          f'🏈 Дополнительные баллы за ГТО: *{university.trp}*\n'
                                          f'🥇 Дополнительные баллы за медаль: *{university.medal}*\n'
                                          f'📚 Дополнительные баллы за СПО на "5": *{university.spo}*\n'
                                          f'💼 Дополнительные баллы за портфолио: *{university.portfolio}*\n'
                                          f'🏃‍ Дополнительные баллы за волонтёрство: *{university.volunteer}*',
                         parse_mode='MarkdownV2')
    else:
        bot.edit_message_text(f'Информация про *{telebot.formatting.escape_markdown(university.name)}*:\n'
                              f'📝 Дополнительные баллы за сочинение: *{university.essay}*\n'
                              f'🏈 Дополнительные баллы за ГТО: *{university.trp}*\n'
                              f'🥇 Дополнительные баллы за медаль: *{university.medal}*\n'
                              f'📚 Дополнительные баллы за СПО на "5": *{university.spo}*\n'
                              f'💼 Дополнительные баллы за портфолио: *{university.portfolio}*\n'
                              f'🏃‍ Дополнительные баллы за волонтёрство: *{university.volunteer}*',
                              message_chat_id,
                              message_id,
                              parse_mode='MarkdownV2')


@bot.message_handler(commands=['university'])
def send_university(message: Message):
    university_name = message.text.split('/university ')
    if len(university_name) < 2:
        keyboard = telebot.types.InlineKeyboardMarkup()
        for university in database.get_universities():
            keyboard.add(
                telebot.types.InlineKeyboardButton(university.name, callback_data=f'university_{university.id}'))
        bot.send_message(message.chat.id, '🏫 Выберите университет для просмотра информации: ', reply_markup=keyboard)
    else:
        university_worker(university_name[1], message.chat.id, message.id, False)


# Вывод всех университетов ( не с базы данных (ПАРСИНГ) )
# TODO: Переделать get_universities на спаршенные данные.
# TODO: Переделать вывод всех СПО, Сочинение с спаршенных данных.

# @bot.message_handler(commands=['university_test'])
# def send_university2(message: Message):
#     keyboard = telebot.types.InlineKeyboardMarkup()
#     for univer_name in b:
#         keyboard.add(telebot.types.InlineKeyboardButton(univer_name, callback_data=f'university2_{univer_name}'))
#     bot.send_message(message.chat.id, 'Привет', reply_markup=keyboard)
# bot.infinity_polling()

# -------------------------------------------------------------
