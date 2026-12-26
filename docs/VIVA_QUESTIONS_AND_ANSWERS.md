# Viva Questions and Answers (25 Core Concepts)

1. **What is full-stack development?**  
   Full-stack development is the practice of building both the client-facing frontend (UI/UX) and the server-side backend (business logic, APIs, authentication, and database) of a complete web application.

2. **What is frontend development?**  
   Frontend development focuses on everything users see and interact with in the browser—built in this project using HTML5, CSS3, Bootstrap 5, and JavaScript.

3. **What is backend development?**  
   Backend development handles server-side logic, data validation, authentication, API routing, and database operations—implemented here using Python and Flask.

4. **What is Flask?**  
   Flask is a lightweight, flexible Python web micro-framework used to build web pages, REST APIs, and server-side applications cleanly using extensions like Flask-SQLAlchemy and Flask-Login.

5. **What is Python?**  
   Python is a high-level, readable, general-purpose programming language widely used for web backends, automation, data science, and scripting.

6. **What is HTML?**  
   HTML (HyperText Markup Language) defines the structure and semantic elements of a web page, such as forms, tables, headings, and navigation links.

7. **What is CSS?**  
   CSS (Cascading Style Sheets) controls the visual presentation of HTML elements, including colors, typography, spacing, and responsive layouts.

8. **What is JavaScript?**  
   JavaScript is the browser scripting language that makes pages interactive—in this project it sends Fetch API requests to Flask, updates DOM tables, and displays toasts and confirmation modals.

9. **What is SQL?**  
   SQL (Structured Query Language) is the standard language used to create, query, update, and manage data inside relational database tables.

10. **What is SQLite?**  
    SQLite is a lightweight, file-based relational database stored in a single `.db` file (`instance/sms.db`), ideal for local development and testing without needing a separate database server.

11. **What is SQLAlchemy?**  
    SQLAlchemy is a Python ORM (Object-Relational Mapper) that lets us define database tables as Python classes (`Student`, `Department`, `Course`) and query them safely without writing raw SQL strings.

12. **What is CRUD?**  
    CRUD stands for **Create, Read, Update, and Delete**—the four fundamental operations performed on persistent database records.

13. **What is an API?**  
    An API (Application Programming Interface) is a defined set of endpoints and rules that allows our JavaScript frontend and Flask backend to exchange structured data cleanly.

14. **What is REST?**  
    REST (Representational State Transfer) is an architectural style for web APIs that uses resource URLs (like `/api/students`) and standard HTTP methods (`GET`, `POST`, `PUT`, `DELETE`).

15. **What is HTTP?**  
    HTTP (HyperText Transfer Protocol) is the request-response protocol used by browsers and servers to communicate over the web, using methods like `GET`/`POST` and status codes like `200`, `201`, `400`, `401`, `404`, and `409`.

16. **What is authentication?**  
    Authentication is verifying *who* the user is—checking the administrator's username/email and hashed password during login.

17. **What is authorization?**  
    Authorization is verifying *what* an authenticated user is allowed to do—for example, blocking unauthenticated visitors from `/dashboard`, `/api/students`, and `/api/reports/students/export` via `@login_required`.

18. **What is password hashing?**  
    Password hashing converts a plaintext password into a one-way cryptographic digest (using `werkzeug.security.generate_password_hash`) so the original password is never stored or readable even if the database is inspected.

19. **What is a primary key?**  
    A primary key (`id`) is a column that uniquely identifies every single row in a database table and cannot be null or duplicated.

20. **What is a foreign key?**  
    A foreign key (`department_id`, `course_id`) is a column in one table that references the primary key of another table, enforcing referential integrity between related records.

21. **What is a database relationship?**  
    A database relationship defines how tables connect—for example, one Department has a one-to-many relationship with many Courses and many Students.

22. **What is a session?**  
    A session is a server-tracked, cryptographically signed cookie mechanism that remembers a logged-in administrator across multiple page loads and API calls until logout or expiration.

23. **What is Git?**  
    Git is a distributed version control system that tracks code changes over time locally using commits and branches.

24. **What is GitHub?**  
    GitHub is a cloud-based platform for hosting Git repositories, collaborating on code, sharing projects publicly or privately, and connecting repositories to cloud deployment services.

25. **How does the complete application work?**  
    When an administrator opens the portal, Flask serves `login.html`. After submitting valid credentials, Flask-Login verifies the password hash and creates a secure session. On pages like Dashboard or Students, JavaScript calls Flask API endpoints (`/api/dashboard/statistics`, `/api/students`) via `fetch()` with a CSRF token. Flask validates inputs, runs SQLAlchemy queries on the SQLite/PostgreSQL database, logs actions in `activity_logs`, and returns JSON that JavaScript renders into the UI.
