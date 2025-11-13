FROM python:3.13.9

WORKDIR /app
COPY requirements.txt /app/
RUN pip install -r requirements.txt

COPY templates /app/templates/
COPY main.py /app/

CMD ["fastapi", "run", "/app/main.py"]
