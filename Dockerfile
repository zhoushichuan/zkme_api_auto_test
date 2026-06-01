FROM python:3.12-slim

COPY requirements.txt /app/requirements.txt
ADD https://github.com/allure-framework/allure2/releases/download/2.29.0/allure_2.29.0-1_all.deb /install/allure_2.29.0-1_all.deb
WORKDIR /app
RUN apt update \
    && apt --fix-broken -y install /install/allure_2.29.0-1_all.deb \
    && apt install -y libgl1 gcc libgmp3-dev \
    && pip install -r requirements.txt \
    # && apt-get install allure -y \
    && apt-get clean