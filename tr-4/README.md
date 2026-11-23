# Trabalho 4 – API REST de Notificações Esportivas

Reimplementação do sistema do Trabalho 2 como um **Web Service REST** usando Python e FastAPI. A comunicação é feita por protocolo HTTP/JSON com requisição e resposta; não são utilizados sockets TCP manuais nem RMI.

## Objetos distribuídos

- `MatchService`: cria, lista e consulta partidas e placares.
- `EventService`: registra o histórico de eventos e atualiza gols.
- `NotificationService`: registra as notificações geradas pelo servidor.

## Estrutura

```text
tr-4/
├── server/                 # Projeto servidor FastAPI
├── client-js/              # Cliente JavaScript (Node.js)
├── client-java/            # Cliente Java
├── tests/                  # Testes da API
├── docs/
└── requirements.txt
```

## Executar o servidor

Na pasta `tr-4`:

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn server.main:app --reload --host 127.0.0.1 --port 8000
```

Documentação Swagger: <http://127.0.0.1:8000/docs>

## Executar os clientes

Node.js:

```bash
node client-js/client.js http://127.0.0.1:8000
```

Java:

```bash
javac -d client-java/out client-java/src/ClientMain.java
java -cp client-java/out ClientMain http://127.0.0.1:8000
```

## Endpoints principais

- `GET /health`
- `GET /matches`
- `POST /matches`
- `GET /matches/{match_id}`
- `GET /matches/{match_id}/score`
- `GET /matches/{match_id}/events`
- `POST /matches/{match_id}/events`
- `GET /notifications`

## Testes

```bash
python3 -m pytest -q
```
