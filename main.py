import sqlite3
import csv
import logging

logger = logging.getLogger('logger')
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')
file_handler = logging.FileHandler('Database.log')
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.INFO)
logger.addHandler(file_handler)

DB = 'movie.sqlite'

class LoadDB:
    """
    Менеджер контекста для считывания базы данных
    """
    def __init__(self, filename, use_row_factory=True):
        self.filename = filename    # Имя БД.
        self.file = None            # Ссылка на открываемый файл.
        self.mode = use_row_factory

    def __enter__(self):
        """
        Соединение с Базой данных, в зависимости от режима (mode) 'курсор'
        будет возвращать строки как кортежи или как словари.
        :return: Self
        """
        if not self.mode:
            self.file = sqlite3.connect(self.filename)
            return self

        self.file = sqlite3.connect(self.filename)
        self.file.row_factory = sqlite3.Row
        return self


    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Делаем коммит и закрываем БД, если есть ошибка, фиксируем в лог-файл, программа аварийно закончиться.
        """
        if exc_type:
            logger.error(
                f'Тип ошибки: {exc_type}\n'
                f'Исключение: {exc_val}'
            )

        if self.file:
            self.file.commit()
            self.file.close()

        return False

    def execute(self, text):
        """
        Создает курсор для БД и отправляем SQL-запрос.
        :param text: Sql-запрос
        :return: <class 'sqlite3.Cursor'>
        """
        if not self.file:
            logger.error('База данных не открыта')
            raise Exception ('База данных не открыта')

        cursor = self.file.cursor().execute(text)
        return cursor

    @staticmethod
    def write_to_csv(file_name: str, text: list[list]) -> None:
        """
        Функция для записи в файл csv.
        :param file_name: "Название файла".csv
        :param text: Текст для записи в файл
        :return: None
        """
        with open(file_name, 'w', newline='', encoding='utf-8') as f:
            try:
                writer = csv.writer(f)
                writer.writerows(text)
            except Exception as e:
                logger.error(e)
                raise Exception (e)
        return


def execute_info(sql: str, csv_filename: str) -> None:
    """
    Функция выполняет sql-запрос к БД, выводит в консоль выборку, и записывает ее в .csv файл.
    :param sql: Sql-запрос
    :param csv_filename: <Имя файла>.csv
    :return: None
    """
    head = None     # Заголовок таблицы.

    with LoadDB(DB) as db:      # Открываем БД в режиме словарей для извлечения заголовков.
        cursor = db.execute(sql)
        for row in cursor:
            head = tuple(row.keys())
            break

    with LoadDB(DB, False) as db:      # Открываем БД в обычном режиме для создания вложенного списка из строк БД.
        cursor = db.execute(sql)

        nested_list = cursor.fetchall()
        nested_list.insert(0, head)

        db.write_to_csv(csv_filename, nested_list)

        for line in nested_list:
            print(line)



# execute_info('SELECT * FROM genre', 'all_genre.csv' )
# execute_info('SELECT * FROM IMDB WHERE Rating > 8.5 ORDER BY Rating DESC', 'ranked_movies.csv')
# execute_info('SELECT * FROM IMDB WHERE Runtime == "120 min"', 'runtime_movies.csv')