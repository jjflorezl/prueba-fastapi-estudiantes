FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
# crear el archivo requirements.txt

# docker build -t estudiantes-fastapi . (crear la imagen del Dockerfile)

# docker run -d --name estudiantes-api -p 8000:8000 estudiantes-fastapi-container estudiantes-fastapi (darle nombre al contenedor y correr el contenedor de la imagen creada)

