import json
import os
from datetime import datetime
from typing import List, Optional


class Book:

    def __init__(self, number: int, title: str, author: str, genre: str, year: int,
                 description: str, is_read: bool = False, is_favorite: bool = False):
        self.number = number
        self.title = title
        self.author = author
        self.genre = genre
        self.year = year
        self.description = description
        self.is_read = is_read
        self.is_favorite = is_favorite
        self.added_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            'number': self.number,
            'title': self.title,
            'author': self.author,
            'genre': self.genre,
            'year': self.year,
            'description': self.description,
            'is_read': self.is_read,
            'is_favorite': self.is_favorite,
            'added_date': self.added_date
        }

    @classmethod
    def from_dict(cls, data):
        book = cls(
            number=data['number'],
            title=data['title'],
            author=data['author'],
            genre=data['genre'],
            year=data['year'],
            description=data['description'],
            is_read=data.get('is_read', False),
            is_favorite=data.get('is_favorite', False)
        )
        book.added_date = data.get('added_date', '')
        return book

    def __str__(self):
        status = "✓ Прочитана" if self.is_read else "○ Не прочитана"
        favorite = "★ В избранном" if self.is_favorite else ""
        return f"{self.number}. {self.title} - {self.author} ({self.year})\n   Жанр: {self.genre}\n   Статус: {status} {favorite}\n   {self.description[:100]}..."


class Library:

    def __init__(self, filename: str = "library.json"):
        self.filename = filename
        self.books: List[Book] = []
        self.next_number = 1
        self.load_from_file()

    def add_book(self, title: str, author: str, genre: str, year: int, description: str) -> Book:
        book = Book(self.next_number, title, author, genre, year, description)
        self.books.append(book)
        self.next_number += 1
        self.save_to_file()
        return book

    def remove_book(self, book_number: int) -> bool:
        for i, book in enumerate(self.books):
            if book.number == book_number:
                del self.books[i]
                self.save_to_file()
                return True
        return False

    def update_read_status(self, book_number: int, is_read: bool) -> bool:
        for book in self.books:
            if book.number == book_number:
                book.is_read = is_read
                self.save_to_file()
                return True
        return False

    def toggle_favorite(self, book_number: int) -> bool:
        for book in self.books:
            if book.number == book_number:
                book.is_favorite = not book.is_favorite
                self.save_to_file()
                return True
        return False

    def get_books(self, sort_by: str = None, filter_genre: str = None,
                  filter_status: str = None) -> List[Book]:
        books = self.books.copy()

        if filter_genre:
            books = [b for b in books if b.genre.lower() == filter_genre.lower()]

        if filter_status:
            if filter_status == "read":
                books = [b for b in books if b.is_read]
            elif filter_status == "unread":
                books = [b for b in books if not b.is_read]
            elif filter_status == "favorite":
                books = [b for b in books if b.is_favorite]

        if sort_by == "title":
            books.sort(key=lambda x: x.title.lower())
        elif sort_by == "author":
            books.sort(key=lambda x: x.author.lower())
        elif sort_by == "year":
            books.sort(key=lambda x: x.year)

        return books

    def search_books(self, keyword: str) -> List[Book]:
        keyword_lower = keyword.lower()
        results = []

        for book in self.books:
            if (keyword_lower in book.title.lower() or
                    keyword_lower in book.author.lower() or
                    keyword_lower in book.description.lower()):
                results.append(book)

        return results

    def get_favorite_books(self) -> List[Book]:
        return [b for b in self.books if b.is_favorite]

    def get_genres(self) -> List[str]:
        genres = set()
        for book in self.books:
            genres.add(book.genre)
        return sorted(list(genres))

    def save_to_file(self):
        try:
            data = {
                'next_number': self.next_number,
                'books': [book.to_dict() for book in self.books]
            }
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка при сохранении: {e}")

    def load_from_file(self):
        if not os.path.exists(self.filename):
            return

        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.next_number = data.get('next_number', 1)
            self.books = [Book.from_dict(book_data) for book_data in data.get('books', [])]
        except Exception as e:
            print(f"Ошибка при загрузке: {e}")


class ConsoleInterface:

    def __init__(self):
        self.library = Library()

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_menu(self):
        print("\n" + "=" * 50)
        print("          T-БИБЛИОТЕКА")
        print("=" * 50)
        print("1. Добавить книгу")
        print("2. Просмотреть все книги")
        print("3. Поиск книг")
        print("4. Избранное")
        print("5. Рекомендации")
        print("6. Управление книгой")
        print("0. Выход")
        print("=" * 50)

    def add_book_menu(self):
        print("\n--- Добавление новой книги ---")

        title = input("Название: ").strip()
        if not title:
            print("Название не может быть пустым!")
            return

        author = input("Автор: ").strip()
        if not author:
            print("Автор не может быть пустым!")
            return

        genre = input("Жанр: ").strip()
        if not genre:
            print("Жанр не может быть пустым!")
            return

        try:
            year = int(input("Год издания: "))
        except ValueError:
            print("Некорректный год!")
            return

        description = input("Краткое описание: ").strip()

        book = self.library.add_book(title, author, genre, year, description)
        print(f"\n✓ Книга '{book.title}' успешно добавлена!")
        print(f"Номер книги: {book.number}")

    def display_books(self, books: List[Book], title: str = "Список книг"):
        if not books:
            print(f"\n{title} пуст.")
            return

        print(f"\n--- {title} ---")
        print(f"Всего книг: {len(books)}\n")

        for book in books:
            print(book)
            print("-" * 40)

    def view_books_menu(self):
        print("\n--- Просмотр книг ---")
        print("1. Все книги")
        print("2. С сортировкой")
        print("3. С фильтрацией")

        choice = input("Выберите опцию (1-3): ").strip()

        if choice == "1":
            books = self.library.get_books()
            self.display_books(books)

        elif choice == "2":
            print("\nСортировать по:")
            print("1. Названию")
            print("2. Автору")
            print("3. Году издания")
            sort_choice = input("Выберите (1-3): ").strip()

            sort_by = None
            if sort_choice == "1":
                sort_by = "title"
            elif sort_choice == "2":
                sort_by = "author"
            elif sort_choice == "3":
                sort_by = "year"

            books = self.library.get_books(sort_by=sort_by)
            self.display_books(books)

        elif choice == "3":
            genres = self.library.get_genres()
            print("\nДоступные жанры:")
            for i, genre in enumerate(genres, 1):
                print(f"{i}. {genre}")

            print("\nФильтр по статусу:")
            print("1. Все")
            print("2. Только прочитанные")
            print("3. Только непрочитанные")
            print("4. Только избранные")

            genre_choice = input("\nВыберите жанр (номер) или Enter для пропуска: ").strip()
            filter_genre = None
            if genre_choice and genre_choice.isdigit():
                idx = int(genre_choice) - 1
                if 0 <= idx < len(genres):
                    filter_genre = genres[idx]

            status_choice = input("Выберите статус (1-4): ").strip()
            filter_status = None
            if status_choice == "2":
                filter_status = "read"
            elif status_choice == "3":
                filter_status = "unread"
            elif status_choice == "4":
                filter_status = "favorite"

            books = self.library.get_books(filter_genre=filter_genre, filter_status=filter_status)
            self.display_books(books)

        input("\nНажмите Enter для продолжения...")

    def search_menu(self):
        print("\n--- Поиск книг ---")
        keyword = input("Введите ключевое слово для поиска: ").strip()

        if not keyword:
            print("Ключевое слово не может быть пустым!")
            return

        results = self.library.search_books(keyword)
        self.display_books(results, f"Результаты поиска: '{keyword}'")
        input("\nНажмите Enter для продолжения...")

    def favorite_menu(self):
        favorites = self.library.get_favorite_books()

        if not favorites:
            print("\nИзбранное пусто.")
            input("\nНажмите Enter для продолжения...")
            return

        self.display_books(favorites, "Избранные книги")

        print("\n1. Удалить из избранного")
        print("2. Вернуться в меню")
        choice = input("Выберите опцию (1-2): ").strip()

        if choice == "1":
            try:
                book_number = int(input("Введите номер книги для удаления из избранного: "))
                if self.library.toggle_favorite(book_number):
                    print("Книга удалена из избранного!")
                else:
                    print("Книга не найдена!")
            except ValueError:
                print("Некорректный номер!")

        input("\nНажмите Enter для продолжения...")

    def recommendations_menu(self):
        print("\n--- Рекомендации ---")

        favorites = self.library.get_favorite_books()
        read_books = [b for b in self.library.books if b.is_read]

        if favorites or read_books:
            favorite_genres = {}
            for book in favorites:
                favorite_genres[book.genre] = favorite_genres.get(book.genre, 0) + 1

            for book in read_books:
                favorite_genres[book.genre] = favorite_genres.get(book.genre, 0) + 1

            if favorite_genres:
                top_genre = max(favorite_genres, key=favorite_genres.get)
                print(f"\nНа основе ваших предпочтений, рекомендуем жанр: {top_genre}")

                recommendations = self.library.get_books(filter_genre=top_genre, filter_status="unread")
                if recommendations:
                    print(f"\nНепрочитанные книги в жанре '{top_genre}':")
                    for book in recommendations[:5]:
                        print(f"  • {book.title} - {book.author}")
                else:
                    print(f"\nУ вас есть все книги в жанре '{top_genre}'!")
            else:
                print("\nПока недостаточно данных для рекомендаций.")
        else:
            print("\nДобавьте книги в избранное или отметьте прочитанные для получения рекомендаций.")

        input("\nНажмите Enter для продолжения...")

    def manage_book_menu(self):
        print("\n--- Управление книгой ---")

        try:
            book_number = int(input("Введите номер книги: "))

            book = None
            for b in self.library.books:
                if b.number == book_number:
                    book = b
                    break

            if not book:
                print("Книга не найдена!")
                input("\nНажмите Enter для продолжения...")
                return

            print(f"\nВыбрана книга: {book.title}")
            print("\n1. Изменить статус прочтения")
            print("2. Добавить/удалить из избранного")
            print("3. Удалить книгу")

            choice = input("\nВыберите действие (1-3): ").strip()

            if choice == "1":
                print("\n1. Отметить как прочитанную")
                print("2. Отметить как непрочитанную")
                status_choice = input("Выберите (1-2): ").strip()

                if status_choice == "1":
                    self.library.update_read_status(book_number, True)
                    print("Книга отмечена как прочитанная!")
                elif status_choice == "2":
                    self.library.update_read_status(book_number, False)
                    print("Книга отмечена как непрочитанная!")

            elif choice == "2":
                self.library.toggle_favorite(book_number)
                for b in self.library.books:
                    if b.number == book_number:
                        status = "добавлена в" if b.is_favorite else "удалена из"
                        print(f"Книга {status} избранное!")
                        break

            elif choice == "3":
                confirm = input(f"Вы уверены, что хотите удалить книгу '{book.title}'? (y/n): ")
                if confirm.lower() == 'y':
                    if self.library.remove_book(book_number):
                        print("Книга удалена!")
                    else:
                        print("Ошибка при удалении!")

        except ValueError:
            print("Некорректный номер!")

        input("\nНажмите Enter для продолжения...")

    def run(self):
        print("\nДобро пожаловать в T-Библиотеку!")
        print("Загрузка данных...")

        while True:
            self.print_menu()
            choice = input("Выберите действие: ").strip()

            if choice == "1":
                self.add_book_menu()
            elif choice == "2":
                self.view_books_menu()
            elif choice == "3":
                self.search_menu()
            elif choice == "4":
                self.favorite_menu()
            elif choice == "5":
                self.recommendations_menu()
            elif choice == "6":
                self.manage_book_menu()
            elif choice == "0":
                print("\nСпасибо за использование T-Библиотеки!")
                print("Данные сохранены. До свидания!")
                break
            else:
                print("\nНеверный выбор! Попробуйте снова.")
                input("Нажмите Enter для продолжения...")


def main():
    app = ConsoleInterface()
    app.run()


if __name__ == "__main__":
    main()