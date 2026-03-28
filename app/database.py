# Импортируем datetime для работы с датой и временем
from datetime import datetime
# Annotated позволяет добавлять метаданные к типам данных
from typing import Annotated
# Импортируем функции SQLAlchemy для работы с SQL-функциями(например now())
from sqlalchemy import func
# Импортируем компоненты для асинхронной работы с базой данных
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
# Импортируем базовые классы и декораторы для определения моделей
from sqlalchemy.orm import DeclarativeBase, declared_attr, Mapped, mapped_column
# Импортируем функцию получения URL-базы данных из конфигурации приложения
from app.config import get_db_url
# Конфигурационные параметры подключения к PostgreSQL
DB_HOST = 'localhost'   #Хост базы данных
DB_PORT = '5433'        #Порт PostgreSQL(стандартный 5432)
DB_NAME = 'fast_api'    #Имя базы данных
DB_USER = 'egor'        #Имя пользователя для подключения
DB_PASSWORD = 'egor4ik' #Пароль пользователя

# получаем полный URL подключения к базе данных из конфигурации
# обычно URL имеет формат: postgresql+asyncpg://user/password@host:port/database
DATABASE_URL = get_db_url()

# создаем асинхронный движок SQLAlchemy
# движок - это основной интерфейс для взаимодействия с базой данных
# он управляет пулом соединений и выполняет SQL-запросы
engine = create_async_engine(DATABASE_URL)

# создаем фабрику асинхронных сессий
# сессия - это рабочая единица для операций с базой данных
# expire_on_commit=False означает, что объекты не будут "протухать" после коммита
# (останутся доступными для чтения вне контекста сессии)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

# определяем переиспользуемые аннотации типов для часто используемых колонок
# это позволяет не повторять одни и те же настройки в каждой модели

# Аннотация для первичного ключа(целое число, автоикремент)
int_pk = Annotated[int, mapped_column(primary_key=True)]

# Аннотация для поля с датой создания
# server_default=func.now() - значение устанавливается на стороне базы данных
# при вставке новой записи 
created_at = Annotated[datetime, mapped_column(server_default=func.now())]

# Аннотация для поля с датой обновления 
# server_default=func.now() - значение при содании
# onupdate=datetime.now - автоматически обновляется при изменении записи
# (используется Python-функция, а не SQL)
updated_at = Annotated[datetime, mapped_column(server_default=func.now(), onupdate=datetime.now)]

# Аннотация для уникальной строки(не может содержать дубликатов)
# nullable=False - поле обязательно для заполнения
str_uniq = Annotated[str, mapped_column(unique=True, nullable=False)]

# Аннотация для необязательной строки
# nullable=True - поле может быть NULL (пустым) в базе данных
str_null_true = Annotated[str, mapped_column(nullable=True)]


class Base(AsyncAttrs, DeclarativeBase):
    """
    Базовый класс для всех моделей базы данных.

    Наследуется от:
    -AsyncAttrs: представляет асинхронный доступ к атрибутам (awaitable_attrs)
    -DeclarativeBase: база для декларатовного определения моделей SQLAlchemy

    Особенности:
    - __abstract__ = True - класс не создает отдельную таблицу в БД,
    используеться только как родительский для других моделей
    - Автоматически генерирует имя таблицы из имени класса
    """
    # указываем, что этот класс абстрактный(не создает таблицу)
    __abstract__ = True

    @declared_attr.directive
    def __tablename__(cls) -> str:
        return f"{cls.__name__.lower()}s"
