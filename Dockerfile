FROM python:3.12-slim

WORKDIR /app

ARG HTTP_PROXY=
ARG HTTPS_PROXY=
ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ENV http_proxy=${HTTP_PROXY} \
    https_proxy=${HTTPS_PROXY} \
    PIP_INDEX_URL=${PIP_INDEX_URL} \
    PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn

COPY requirements.txt .

# ultralytics 会拉 opencv-python（要 libxcb），装完后强制换回 headless
RUN pip install --no-cache-dir -i ${PIP_INDEX_URL} torch torchvision \
 && pip install --no-cache-dir -i ${PIP_INDEX_URL} -r requirements.txt \
 && pip install --no-cache-dir -i ${PIP_INDEX_URL} --force-reinstall opencv-python-headless

COPY app/ app/
COPY static/ static/
COPY weights/best.pt weights/best.pt

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
