# One image for both the web app and the gatherer; docker-compose.yaml picks
# the command. servers.txt is not part of the image: mount it at
# /app/servers.txt.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --system --create-home pkg-status
USER pkg-status

EXPOSE 5000
CMD ["gunicorn", "pkgstatus:app", "-b", "0.0.0.0:5000", "-w", "2", "--log-level=info"]
