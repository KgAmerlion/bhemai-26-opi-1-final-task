# FastAPI Microservices: ToDo + Short URL


- GitHub: https://github.com/KgAmerlion/bhemai-26-opi-1-final-task
- Docker Hub: https://hub.docker.com/repository/docker/kgaml1/todo-service/general
- Docker Hub: https://hub.docker.com/repository/docker/kgaml1/shorturl-service/general


| Сервис | Порт | Swagger |
|---|---|---|
| `todo_app` | 8000 | http://localhost:8000/docs |
| `shorturl_app` | 8001 | http://localhost:8001/docs |


## Локальный запуск

```bash
# ToDo
cd todo_app
pip install -r requirements.txt
DATA_DIR=./data uvicorn main:app --reload --port 8000
(Windows $env:DATA_DIR = "./data"; uvicorn main:app --port 8000)

# Short URL
cd shorturl_app
pip install -r requirements.txt
DATA_DIR=./data uvicorn main:app --reload --port 8001
(Windows $env:DATA_DIR = "./data"; uvicorn main:app --port 8001)
```

## Запуск через Docker
```bash
docker build -t <login>/todo-service:latest todo_app/
docker build -t <login>/shorturl-service:latest shorturl_app/

docker run -d --name todo -p 8000:80 -v todo_data:/app/data <login>/todo-service:latest
docker run -d --name shorturl -p 8001:80 -v shorturl_data:/app/data <login>/shorturl-service:latest
```