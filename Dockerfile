FROM python:3
WORKDIR /app
COPY script.py run.py ./
ENTRYPOINT ["python", "-u", "/app/run.py"]