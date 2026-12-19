authors_db = {
    1: {"id": 1, "name": "Станислав Лем", "country": "Польша"},
    2: {"id": 2, "name": "Фёдор Достоевский", "country": "Россия"},
    3: {"id": 3, "name": "Агата Кристи", "country": "Великобритания"},
}

books_db = {
    1: {"id": 1, "title": "Солярис", "author_id": 1, "year": 1961,
        "genre": "фантастика", "rating": 4.6, "available": True},
    2: {"id": 2, "title": "Преступление и наказание", "author_id": 2, "year": 1866,
        "genre": "классика", "rating": 4.8, "available": True},
    3: {"id": 3, "title": "Убийство в Восточном экспрессе", "author_id": 3, "year": 1934,
        "genre": "детектив", "rating": 4.5, "available": False},
    4: {"id": 4, "title": "Футурологический конгресс", "author_id": 1, "year": 1971,
        "genre": "фантастика", "rating": 4.2, "available": True},
}

counters = {"author": 3, "book": 4}


def new_id(kind):
    counters[kind] += 1
    return counters[kind]
