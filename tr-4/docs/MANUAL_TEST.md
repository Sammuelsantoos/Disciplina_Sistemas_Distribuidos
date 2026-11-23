# Manual de Testes – Trabalho 4

## 1. Iniciar o servidor

Na raiz de `tr-4`:

```bash
python3 -m uvicorn server.main:app --host 127.0.0.1 --port 8000
```

Abra <http://127.0.0.1:8000/docs> para testar pela interface Swagger.

## 2. Criar partida

Endpoint `POST /matches`:

```json
{"match_id": 1, "home_team": "Ceará", "away_team": "Fortaleza"}
```

## 3. Registrar gol

Endpoint `POST /matches/1/events`:

```json
{"event_id": 1, "event_type": "GOL", "description": "Gol de cabeça", "team": "Ceará"}
```

## 4. Consultar placar e histórico

- `GET /matches/1/score`
- `GET /matches/1/events`
- `GET /notifications`

## 5. Testar os clientes

Em outro terminal, execute o cliente JavaScript:

```bash
node client-js/client.js
```

Em outro terminal, compile e execute o cliente Java:

```bash
javac -d client-java/out client-java/src/ClientMain.java
java -cp client-java/out ClientMain
```

## 6. Testes automatizados

```bash
python3 -m pytest -q
```
