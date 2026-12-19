FROM python:3.12-slim

WORKDIR /app

COPY index.html ./index.html
COPY src/app.js src/cms.js src/styles.css ./src/
COPY tools/cms_relay.py tools/dev_server.py tools/web_server.py ./tools/

ENV BIND=0.0.0.0 PORT=8766 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8766

CMD ["python3", "tools/web_server.py"]
