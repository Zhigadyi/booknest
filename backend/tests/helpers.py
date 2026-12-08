def book_data(**over):
    data = {
        "title": "Тест",
        "author_id": 1,
        "isbn": "9780306406157",
        "year": 2000,
        "genre": "fiction",
        "pages": 100,
        "copies_total": 2,
        "copies_available": 1,
        "description": "",
    }
    return data | over
