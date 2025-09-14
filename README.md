# Grocery Store Flask App

A simple web-based grocery store management system built with Flask and SQLAlchemy.  
This app supports user registration, login, product/category management, cart, and order processing, with admin and user roles.

## Features

- User registration, login, logout, and profile management
- Admin dashboard for managing categories and products
- Add, edit, and delete categories and products (admin only)
- Product search by name or category
- Shopping cart functionality
- Order checkout and order history
- Password change functionality
- SQLite database (default: `data.db`)
- Session-based authentication and authorization

## Requirements

- Python 3.7+
- Flask
- Flask-SQLAlchemy
- Werkzeug

## Setup

1. **Clone the repository:**
    ```sh
    git clone https://github.com/yourusername/grocery-store-flask.git
    cd grocery-store-flask
    ```

2. **Create and activate a virtual environment (optional but recommended):**
    ```sh
    python -m venv venv
    venv\Scripts\activate  # On Windows
    # or
    source venv/bin/activate  # On Mac/Linux
    ```

3. **Install dependencies:**
    ```sh
    pip install -r requirements.txt
    ```

4. **Run the application:**
    ```sh
    python app.py
    ```

5. **Access the app:**
    - Open your browser and go to [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Default Admin Account

- **Username:** `admin`
- **Password:** `admin`

## Project Structure

```
grocery-store-flask/
│
├── app.py
├── requirements.txt
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── profile.html
│   ├── admin.html
│   ├── order.html
│   ├── cart.html
│   ├── search_results.html
│   └── categories/
│       ├── add.html
│       ├── edit.html
│       ├── show.html
│       └── delete.html
│   └── products/
│       ├── add.html
│       ├── edit.html
│       └── delete.html
└── static/
```

## Environment Variables

You can override default settings by creating a `.env` file or setting environment variables:

- `SQLALCHEMY_DATABASE_URI` (default: `sqlite:///data.db`)
- `SECRET_KEY` (default: `laarchatbe`)

## Notes

- For development, the database is automatically created if it does not exist.
- If you change the models, delete `data.db` to reset the schema (for development only).
- For production, use Flask-Migrate for database migrations.

## License

This project is licensed under the MIT License.

---

**Happy coding!**