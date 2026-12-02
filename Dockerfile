FROM python:3.12-slim

WORKDIR /tests
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir -e ".[dev]"
COPY . .

# docker build -t petstore-tests . && docker run --rm -e PETSTORE_URL=... petstore-tests
CMD ["pytest"]
