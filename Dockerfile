FROM python:3.13-alpine

COPY requirements.txt /tmp/requirements.txt
RUN apk update && \
    apk --no-cache upgrade && \
    pip install --upgrade pip && \
    pip install -r /tmp/requirements.txt

ARG UID=1000
ARG GID=${UID}

RUN addgroup -g ${GID} dnm && \
    adduser -u ${UID} -G dnm -h /home/dnm -D dnm

USER dnm
WORKDIR /opt/domain_manager
COPY --chown="dnm:dnm" . .

ENV PYTHONUNBUFFERED 1
ENV PYTHONPATH="/opt/domain_manager/src:${PYTHONPATH}"

CMD ["python", "src/main.py"]
