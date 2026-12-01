# Viajes Aventura

A database-driven tourism management system developed
collaboratively by three Cybersecurity Engineering
students during their first academic year (2026).

## Features

- User authentication and account management.
- Password hashing using PBKDF2-SHA256.
- Role-based access control (RBAC).
- Account lockout after failed login attempts.
- Destination, travel package and reservation management.
- Parameterized SQL queries.
- Persistent data storage using MySQL.

## Technologies

- Python
- MySQL
- PyMySQL
- Object-Oriented Programming (OOP)
- Repository Pattern
- Bizagi Modeler (BPMN)

## Project Structure

- `configuracion/` — Database connection.
- `modelos/` — Application models.
- `repositorios/` — Database access and operations.
- `main.py` — Application entry point.
- `schema.sql` — Database initialization.

## Installation

1. Install Python 3 and MySQL Server.
2. Install the required Python dependency:

   ```bash
   pip install -r requirements.txt
   ```

3. Execute `schema.sql` in MySQL.
4. Configure your local database connection in
   `configuracion/conexion.py`.
5. Run the application:

   ```bash
   python main.py
   ```

## My Contributions

- Database design and SQL implementation.
- Development of the main application workflow.
- Repository development and integration.
- Collaborative code review and debugging.

## Project Status

Completed academic project, preserved as a record
of our first-year development experience.

Some features, such as reservation filtering by status,
have known limitations.

The source code is written in Spanish.

This project was developed for educational purposes
and is not intended for production use.

## Contributors

This project was developed collaboratively by three students.

- [Javier-g1t](https://github.com/Javier-g1t)
- [fish-with-one-salad](https://github.com/fish-with-one-salad)
- Additional team member (not publicly listed).


## Business Process Modeling

BPMN diagram illustrating the reservation workflow,
including package selection, data validation,
confirmation and database registration.

![Reservation Process](docs/Viajes_aventura.png)
