from flask import Flask, request
from flask_restful import Resource, Api

app = Flask(__name__)
api = Api(app)

# In-memory database
books = {}
book_counter = 1


class BookListResource(Resource):
    def get(self):
        """GET /books -> return all books (with optional ?author= filter)"""
        author_filter = request.args.get("author")
        result = list(books.values())

        if author_filter:
            result = [b for b in result if b["author"].lower() == author_filter.lower()]

        return {"books": result}, 200

    def post(self):
        """POST /books -> add a new book"""
        global book_counter
        data = request.get_json()

        title = data.get("title")
        author = data.get("author")
        year = data.get("year")

        errors = {}
        if not title:
            errors["title"] = "Title is required"
        if not author:
            errors["author"] = "Author is required"
        if not year:
            errors["year"] = "Year is required"

        if errors:
            return {"message": "Validation error", "errors": errors}, 400

        books[book_counter] = {
            "id": book_counter,
            "title": title,
            "author": author,
            "year": year
        }
        created = books[book_counter]
        book_counter += 1
        return {"message": "Book added", "book": created}, 201


class BookResource(Resource):
    def get(self, id):
        """GET /books/<id> -> fetch one book"""
        if id not in books:
            return {"message": "Book not found"}, 404
        return books[id], 200

    def put(self, id):
        """PUT /books/<id> -> update book details"""
        if id not in books:
            return {"message": "Book not found"}, 404

        data = request.get_json()
        if not data:
            return {"message": "JSON body required"}, 400

        book = books[id]
        book["title"] = data.get("title", book["title"])
        book["author"] = data.get("author", book["author"])
        book["year"] = data.get("year", book["year"])

        return {"message": "Book updated", "book": book}, 200

    def delete(self, id):
        """DELETE /books/<id> -> remove book"""
        if id not in books:
            return {"message": "Book not found"}, 404
        deleted = books.pop(id)
        return {"message": "Book deleted", "book": deleted}, 200


# Register endpoints
api.add_resource(BookListResource, "/books")
api.add_resource(BookResource, "/books/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)
