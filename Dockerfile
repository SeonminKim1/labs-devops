FROM python:3.8

ADD requirements.dev.txt .

RUN pip install -r requirements.dev.txt

ADD templates templates
ADD app.py .
ADD test_utils.py .
ADD utils.py .

CMD ["python", "app.py"]