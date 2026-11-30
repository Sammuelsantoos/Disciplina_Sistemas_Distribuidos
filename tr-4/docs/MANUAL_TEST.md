# Manual de Testes – Trabalho 4

## 1. Iniciar o servidor

Na raiz de `tr-4` (com o ambiente virtual `venv` ativado):

```bash
python3 -m uvicorn server.main:app --reload --host 127.0.0.1 --port 8000
```

Abra <http://127.0.0.1:8000/docs> no navegador para testar pela interface interativa Swagger UI (ou verifique a disponibilidade em `GET /health`).

---

## 2. Criar partida

Endpoint `POST /matches`:

```json
{
  "match_id": 1,
  "home_team": "Ceará",
  "away_team": "Fortaleza"
}
```

**Resultado esperado:** `HTTP 201 Created` retornando a partida criada com placar `0 x 0` e gravação da linha correspondente em `server/data/matches.csv`.

---

## 3. Registrar eventos (`GOL`, `CARD` e `END`)

Endpoint `POST /matches/1/events`:

### 3.1. Registrar gol (`GOL`)
```json
{
  "event_id": 1,
  "event_type": "GOL",
  "description": "Gol de cabeça após escanteio aos 18 minutos",
  "team": "Ceará",
  "player": "Erick Pulga"
}
```

### 3.2. Registrar cartão (`CARD`)
```json
{
  "event_id": 2,
  "event_type": "CARD",
  "description": "Cartão amarelo por falta tática aos 34 minutos",
  "team": "Fortaleza",
  "player": "Tinga"
}
```

### 3.3. Registrar encerramento (`END`)
```json
{
  "event_id": 3,
  "event_type": "END",
  "description": "Fim de partida no Castelão",
  "team": null,
  "player": null
}
```

**Resultado esperado:** `HTTP 201 Created` para cada evento, incremento automático do placar do `Ceará` em `server/data/matches.csv` e acréscimo das linhas via stream em `server/data/events.csv`.

---

## 4. Consultar placar, histórico e notificações

- `GET /matches/1/score` – Deve retornar o placar atualizado (`Ceará 1 x 0 Fortaleza`).
- `GET /matches/1/events` – Deve listar os 3 eventos registrados na partida.
- `GET /notifications` – Deve listar as notificações emitidas (`MATCH_CREATED`, `GOL`, `CARD` e `END`) em ordem da mais recente para a mais antiga.

---

## 5. Testar os clientes (interação multi-linguagem)

Com o servidor ativo em um terminal, execute os clientes em terminais separados:

### Cliente JavaScript (Node.js)
```bash
node client-js/client.js http://127.0.0.1:8000
```

### Cliente Java (HTTP/1.1)
```bash
javac -d client-java/out client-java/src/ClientMain.java
java -cp client-java/out ClientMain http://127.0.0.1:8000
```

Teste criar uma segunda partida (ex.: `match_id: 2`) por um cliente e registrar gols ou consultar o placar pelo outro cliente, verificando a exibição formatada no terminal.

---

## 6. Testes automatizados

Na raiz de `tr-4`, execute a suíte de testes com `pytest`:

```bash
python3 -m pytest -q
```
