# Biblioteca personal

Aplicación web construida con Flask para gestionar una biblioteca personal. Todas las vistas HTML se generan con plantillas Jinja2 que aprovechan variables, condicionales, bucles y herencia para mantener un código limpio.

## Requisitos

- Python 3.10+
- Dependencias listadas en `requirements.txt`

Instala los requisitos con:

```bash
pip install -r requirements.txt
```

## Ejecución

Inicializa la base de datos SQLite y ejecuta la aplicación con:

```bash
flask --app app run --debug
```

La aplicación estará disponible en <http://localhost:5000>.

## Funcionalidades

- Listado de libros con opciones para editar o eliminar.
- Formulario para agregar nuevos libros.
- Edición de libros existentes con datos precargados.
- Confirmación antes de eliminar un libro.
- Búsqueda por título, autor o género.
- Mensajes flash para notificar acciones exitosas o errores.
