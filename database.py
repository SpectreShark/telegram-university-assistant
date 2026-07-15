import sqlite3
from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum
from parser_universitites_ballov import spisok_ballov
# TODO: ПОМЕНЯТЬ БАЗУ ДАННЫХ С ТЕСТОВОЙ НА НОРМАЛЬНУЮ (database.db)
db = sqlite3.connect('shows.db', check_same_thread=False)
cur = db.cursor()
cur.execute('''CREATE TABLE IF NOT EXISTS events(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    university_id BIGINT,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    points INT,
    date timestamp NOT NULL,
    theme INT
)''')

cur.execute('''CREATE TABLE IF NOT EXISTS universities(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    university_name TEXT NOT NULL,
    essay INTEGER,
    trp INTEGER,
    medal INTEGER,
    spo INTEGER,
    portfolio INTEGER,
    volunteer INTEGER
)''')

cur.execute('''CREATE TABLE IF NOT EXISTS favourites(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id BIGINT,
    event_id BIGINT
)''')
# TODO: ОТПРАВКА ДАННЫХ В ТАБЛИЦУ (для малых данных)
# cur.execute("INSERT INTO universities VALUES (18, 'МГУ тест', 11, 22, 33, 44, 55, 66)")
# TODO: ОТПРАВКА ДАННЫХ В ТАБЛИЦУ (для больших данных (!В ВИДЕ КОРТЕЖА!))
# ( знаков ? столько же сколько и данных в таблице)


# cur.executemany("INSERT INTO universities VALUES (?, ?, ?, ?, ?, ?, ?, ? )", (tuple(spisok_ballov),))


# TODO: УДАЛЕНИЕ ДАННЫХ ИЗ ТАБЛИЦЫ
# Где в FROM ... WHERE ( ... название таблицы, где удалить нужно)
# volunteer > 60 условие удаления или можно без условия написать по
# по какой категории удалить.
# cur.execute("DELETE FROM universities WHERE id")
# db.commit()
# db.close()


@dataclass
class University:
    id: int
    name: str

    essay: int
    trp: int
    medal: int
    spo: int
    portfolio: int
    volunteer: int


class EventTheme(IntEnum):
    OLYMPIAD = 0,
    SPORT = 1,
    IT = 2,
    DESIGNER = 3,
    CULTURAL = 4,
    VOLUNTEER = 5

    @staticmethod
    def theme_from_id(theme_id: int) -> 'EventTheme':
        match theme_id:
            case 0:
                return EventTheme.OLYMPIAD
            case 1:
                return EventTheme.SPORT
            case 2:
                return EventTheme.IT
            case 3:
                return EventTheme.DESIGNER
            case 4:
                return EventTheme.CULTURAL
            case 5:
                return EventTheme.VOLUNTEER

    def readable_name(self) -> str:
        match self.value:
            case EventTheme.OLYMPIAD:
                return 'Олимпиады'
            case EventTheme.SPORT:
                return 'Спортивное'
            case EventTheme.IT:
                return 'IT'
            case EventTheme.DESIGNER:
                return 'Дизайнерское'
            case EventTheme.CULTURAL:
                return 'Культурное'
            case EventTheme.VOLUNTEER:
                return 'Волонтёрство'

    @staticmethod
    def values() -> list['EventTheme']:
        return [EventTheme.OLYMPIAD, EventTheme.SPORT, EventTheme.IT, EventTheme.DESIGNER, EventTheme.CULTURAL,
                EventTheme.VOLUNTEER]

    def __repr__(self) -> str:
        return f'EventTheme<name={self.name} value={self.value}>'

    def __str__(self) -> str:
        return self.__repr__()


@dataclass
class Event:
    id: int
    university_id: int | None
    name: str
    description: str
    points: int  # количество баллов, которые дают при поступлении, если участвовать в мероприятии
    date: datetime
    theme: EventTheme


def get_universities() -> list[University]:
    """Возвращает список всех доступных университетов (ВУЗов)."""
    cursor = cur.execute('SELECT * FROM universities')
    raw_universities = cursor.fetchall()

    universities = []
    for university in raw_universities:
        universities.append(University(
            id=university[0],
            name=university[1],
            essay=university[2],
            trp=university[3],
            medal=university[4],
            spo=university[5],
            portfolio=university[6],
            volunteer=university[7]
        ))

    return universities


def get_events_by_theme(theme: EventTheme) -> list[Event]:
    """Возвращает список со всеми мероприятиями, принадлежащими к этой теме."""
    cursor = cur.execute('SELECT * FROM events WHERE theme = ?', (theme.value,))
    raw_events = cursor.fetchall()

    events = []
    for event in raw_events:
        events.append(Event(
            id=event[0],
            university_id=event[1],
            name=event[2],
            description=event[3],
            points=event[4],
            date=datetime.fromtimestamp(event[5] // 1000),
            theme=EventTheme.theme_from_id(event[6])
        ))

    return events


def get_event(event_id: int) -> Event | None:
    """
    Возвращает мероприятие по его ID или `None`, если мероприятие не найдено.
    :param event_id: ID мероприятия.
    :return: Мероприятие или `None`, если оно не найдено.
    """

    cursor = cur.execute('SELECT * FROM events WHERE id = ?', (event_id,))
    event = cursor.fetchone()

    # TODO: figure out how to right do this
    if not event or event is None:
        return None

    return Event(
        id=event[0],
        university_id=event[1],
        name=event[2],
        description=event[3],
        points=event[4],
        date=datetime.fromtimestamp(event[5] // 1000),
        theme=EventTheme.theme_from_id(event[6])
    )


def find_university_by_id(university_id: int) -> University | None:
    """Возвращает университет (ВУЗ) по-указанному ID или ничего, если университет не найден."""
    cursor = cur.execute('SELECT * FROM universities WHERE id = ?', (university_id,))
    university = cursor.fetchone()

    # TODO: figure out how to right do this
    if not university or university is None:
        return None

    return University(
        id=university[0],
        name=university[1],
        essay=university[2],
        trp=university[3],
        medal=university[4],
        spo=university[5],
        portfolio=university[6],
        volunteer=university[7]
    )


def create_event(university_id: int, name: str, description: str, points: int, date: datetime, theme: EventTheme):
    """
    Создаёт новое мероприятие в базе данных.
    :param university_id: ID университета в базе данных
    :param name: Название мероприятия
    :param description: Описание мероприятия.
    :param points: Количество дополнительных баллов при поступлении.
    :param date: Дата проведения мероприятия.
    :raise Exception: Если такое мероприятие уже было создано.
    """

    cursor_check = cur.execute('SELECT id FROM events WHERE name LIKE ? AND university_id = ? AND date = ?',
                               (f'%{name}%', str(university_id), date))
    check = cursor_check.fetchone()

    # TODO: figure out how to right do this
    if check or check is not None:
        raise Exception('Мероприятие для данного университета с таким названием уже существует.')

    cur.execute('INSERT INTO events (university_id, name, description, points, date, theme) VALUES (?, ?, ?, ?, ?, ?)',
                (university_id, name, description, points, date, int(theme)))
    db.commit()


def delete_event(event_id: int):
    """Удаляет мероприятие по его ID. Может вызвать Exception, если мероприятие не найдено."""
    cursor = cur.execute('SELECT * FROM events WHERE id = ?', (event_id,))
    check_event = cursor.fetchone()

    # TODO: figure out how to right do this
    if not check_event or check_event is None:
        raise Exception('Мероприятие с указанным ID не найдено.')

    cur.execute('DELETE FROM events WHERE id = ?', (event_id,))
    db.commit()


def favourite_event(user_id: int, event_id: int):
    """Добавляет мероприятие в избранные пользователя."""
    cursor = cur.execute('SELECT * FROM favourites WHERE user_id = ? AND event_id = ?', (user_id, event_id))
    check_favourites = cursor.fetchone()

    # TODO: figure out how to right do this
    if check_favourites or check_favourites is not None:
        raise Exception('Это мероприятие уже находится в избранном.')

    cur.execute('INSERT INTO favourites(user_id, event_id) VALUES (?, ?)', (user_id, event_id))
    db.commit()


def unfavourite_event(user_id: int, event_id: int):
    """Удаляет мероприятие из избранных пользователя."""
    cursor = cur.execute('SELECT * FROM favourites WHERE user_id = ? AND event_id = ?', (user_id, event_id))
    check_favourites = cursor.fetchone()

    # TODO: figure out how to right do this
    if not check_favourites or check_favourites is None:
        raise Exception('Это мероприятие ещё не находится в избранном.')

    cur.execute('DELETE FROM favourites WHERE user_id = ? AND event_id = ?', (user_id, event_id))
    db.commit()


def get_favourite_events(user_id: int) -> list[Event]:
    """Получение списка избранных мероприятий пользователя."""
    cursor = cur.execute('SELECT event_id FROM favourites WHERE user_id = ?', (user_id,))
    raw_events = cursor.fetchall()

    events = []
    for event in raw_events:
        events.append(get_event(event[0]))

    return events


def is_favourite_event(event_id: int, user_id: int) -> bool:
    """Показывает, добавлено ли мероприятие в избранное у пользователя."""
    cursor = cur.execute('SELECT * FROM favourites WHERE event_id = ? AND user_id = ?', (event_id, user_id,))
    return cursor.fetchone() is not None


def find_university_by_name(name: str) -> University | None:
    """Возвращает университет (ВУЗ) по указанному названию или ничего, если университет не найден."""
    cursor = cur.execute('SELECT * FROM universities WHERE university_name LIKE ?', (f'%{name}%',))
    university = cursor.fetchone()

    # TODO: figure out how to right do this
    if not university or university is None:
        return None

    return University(
        id=university[0],
        name=university[1],
        essay=university[2],
        trp=university[3],
        medal=university[4],
        spo=university[5],
        portfolio=university[6],
        volunteer=university[7]
    )
