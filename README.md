# Cursos Web

Aplicación web desarrollada con Django como proyecto de aprendizaje y práctica de desarrollo de software.

El proyecto busca facilitar la gestión y consulta de cursos mediante una aplicación web.

## Tecnologías utilizadas

- Python
- Django
- PostgreSQL
- HTML
- CSS
- Tailwind CSS
- JavaScript

## Requisitos

- Python 3.13 o una versión compatible.
- PostgreSQL.
- Git.

## Instalación

1. Clonar el repositorio:

   ```bash
   git clone https://github.com/yamid-13/proyectoAsmet.git
   ```

2. Entrar en la carpeta del proyecto:

   ```bash
   cd proyectoAsmet
   ```

3. Crear un entorno virtual:

   ```bash
   python -m venv venv
   ```

4. Activar el entorno virtual en Windows:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

5. Instalar las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```


## Configuración

Crear el archivo `.env` dentro de `proyectoAsmet/proyectoAsmet`, utilizando como referencia el archivo `.env.example` de la raíz del repositorio.

Desde la carpeta `proyectoAsmet`, ejecutar:

```powershell
Copy-Item ..\.env.example .\proyectoAsmet\.env
```

Configurar las variables con los datos de PostgreSQL, la clave secreta de Django y las credenciales de Mailtrap.

No compartir ni publicar el archivo `.env`.

## Base de datos

Crear en PostgreSQL una base de datos con el nombre indicado en `DB_NAME` dentro del archivo `.env`.

Después ejecutar las migraciones:

```bash
python manage.py migrate
```

## Ejecutar el proyecto

Iniciar el servidor de desarrollo:

```bash
python manage.py runserver
```

Abrir en el navegador:

http://127.0.0.1:8000/

## Autor

Proyecto desarrollado como parte del proceso de formación y fortalecimiento de habilidades en desarrollo de software.