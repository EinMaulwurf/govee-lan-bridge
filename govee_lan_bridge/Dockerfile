FROM python:3.12-alpine

WORKDIR /app
COPY bridge.py run.py web.py devices.html ./
CMD ["python", "-u", "/app/run.py"]
