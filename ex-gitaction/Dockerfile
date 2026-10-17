FROM python:3.8-slim AS builder

ADD requirements.dev.txt requirements.dev.txt

RUN pip install -r requirements.dev.txt

FROM python:3.8-slim-buster
COPY --from=builder /usr/local/lib/python3.8/site-packages/ /usr/local/lib/python3.8/site-packages/

ADD templates templates

ADD app.py .

ADD utils.py .

CMD ["python", "app.py"]