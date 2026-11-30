# Trabalho 4 – API REST de Notificações Esportivas

Reimplementação do sistema do Trabalho 2 como um **Web Service REST** usando Python e FastAPI. A comunicação é feita por protocolo HTTP/JSON com requisição e resposta, mantendo a persistência dos dados em arquivos CSV através dos modelos e fluxos de entrada/saída (*streams*) da aplicação; não são utilizados sockets TCP manuais nem RMI.

## Objetos distribuídos

- `MatchService`: cria, lista, consulta e persiste partidas e placares (`matches.csv`).
- `EventService`: valida e registra o histórico de eventos em CSV via streams (`events.csv`) e atualiza gols.
- `NotificationService`: registra e lista as notificações geradas pelo servidor.

## Estrutura

```text
tr-4/
├── server/                     # Projeto servidor FastAPI
│   ├── app/
│   │   ├── models/             # Entidades de domínio e serialização CSV (Match, MatchEvent)
│   │   ├── schemas/            # Esquemas Pydantic de validação e resposta
│   │   ├── services/           # Serviços distribuídos (Match, Event, Notification)
│   │   └── streams/            # Leitura e escrita incremental de eventos CSV
│   ├── data/                   # Arquivos CSV persistidos (matches.csv, events.csv)
│   └── main.py                 # Ponto de entrada da API FastAPI
├── client-js/                  # Cliente interativo JavaScript (Node.js)
├── client-java/                # Cliente interativo Java (HTTP/1.1)
├── tests/                      # Testes automatizados da API
├── docs/                       # Documentação complementar e roteiro de testes
└── requirements.txt
```

## Executar o servidor

Na pasta `tr-4`:

```bash
python3 -m pip install -r requirements.txt
python3 -m uvicorn server.main:app --reload --host 127.0.0.1 --port 8000
```

Documentação interativa (Swagger UI): <http://127.0.0.1:8000/docs>

## Executar os clientes

Node.js (requer Node 18+):

```bash
node client-js/client.js http://127.0.0.1:8000
```

Java (requer JDK 16+):

```bash
javac -d client-java/out client-java/src/ClientMain.java
java -cp client-java/out ClientMain http://127.0.0.1:8000
```

## Endpoints principais

- `GET /` – Metadados e links principais do serviço
- `GET /health` – Verificação de disponibilidade da API
- `GET /matches` – Lista todas as partidas cadastradas
- `POST /matches` – Cadastra uma nova partida
- `GET /matches/{match_id}` – Consulta os detalhes de uma partida
- `GET /matches/{match_id}/score` – Consulta o placar atualizado da partida
- `GET /matches/{match_id}/events` – Lista o histórico de eventos da partida
- `POST /matches/{match_id}/events` – Registra um novo evento (`GOL`, `CARD` ou `END`)
- `GET /notifications` – Lista as notificações emitidas pela API

## Testes

```bash
python3 -m pytest -q
```
