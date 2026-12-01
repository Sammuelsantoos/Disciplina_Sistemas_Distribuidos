# Manual de Testes – Servidor e Clientes em Computadores Diferentes

Este roteiro descreve como executar a API em **um computador (servidor)** e os clientes
JavaScript/Java em **outro computador (cliente)**, na mesma rede local (LAN ou Wi-Fi).

## 0. Topologia do teste

```text
Computador A (servidor)                 Computador B (cliente)
┌───────────────────────────┐           ┌───────────────────────────┐
│ uvicorn 0.0.0.0:8000      │  HTTP/JSON│ node client-js/client.js  │
│ FastAPI + CSV             │◄─────────►│ java ClientMain           │
│ IP: 192.168.0.10          │  porta 8000│ IP: 192.168.0.20         │
└───────────────────────────┘           └───────────────────────────┘
```

- Os CSVs (`server/data/matches.csv` e `server/data/events.csv`) ficam **somente no
  computador servidor**. Os clientes não precisam do código do servidor nem desses arquivos.
- Os clientes só precisam da URL `http://<IP-DO-SERVIDOR>:8000`.
- As duas máquinas devem estar na mesma rede e conseguir se enxergar (ping).

---

## 1. Preparar o computador servidor (Computador A)

### 1.1. Requisitos

- Python 3.10+ e o projeto `tr-4` copiado (ex.: pendrive, Git ou pasta compartilhada).
- Porta **8000** livre.

### 1.2. Instalar dependências

Na raiz do projeto:

```bash
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows (PowerShell/CMD)

python3 -m pip install -r requirements.txt
```

### 1.3. Descobrir o IP do servidor na rede

**Linux:**

```bash
hostname -I
# ou
ip addr show | grep "inet "
```

**macOS:**

```bash
ipconfig getifaddr en0        # Wi-Fi
ipconfig getifaddr en1        # cabo (quando aplicável)
```

**Windows (PowerShell/CMD):**

```powershell
ipconfig
```

Use o endereço IPv4 da rede local, por exemplo `192.168.0.10`.
**Não use `127.0.0.1`** nas máquinas clientes: isso aponta para o próprio cliente.

### 1.4. Subir a API aceitando conexões da rede

O ponto essencial é `--host 0.0.0.0`, que faz o servidor escutar em todas as interfaces
(com `127.0.0.1` ele só aceitaria conexões locais):

```bash
python3 -m uvicorn server.main:app --host 0.0.0.0 --port 8000
```

> Para desenvolvimento, pode-se acrescentar `--reload`. Em execução de teste com
> clientes remotos, prefira **sem** `--reload`, para evitar reinícios no meio do teste.

Saída esperada:

```text
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Deixe esse terminal aberto durante todo o teste. Confira localmente:

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

### 1.5. Liberar a porta no firewall do servidor

**Ubuntu/Debian (ufw):**

```bash
sudo ufw allow 8000/tcp
sudo ufw status
```

**Fedora/RHEL (firewalld):**

```bash
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```

**Windows:** em *Firewall do Windows Defender → Configurações avançadas → Regras de
entrada → Nova regra → Porta → TCP → 8000 → Permitir*. Na primeira execução, o
Windows também pode exibir um aviso; escolha permitir acesso em **Redes privadas**.

**macOS:** em *Ajustes do Sistema → Rede → Firewall*, permita conexões de entrada para
o Python (ou desative temporariamente o firewall para o teste).

---

## 2. Validar a conexão a partir do computador cliente (Computador B)

Antes de abrir os clientes, teste a rede:

```bash
# Linux/macOS
ping 192.168.0.10
curl http://192.168.0.10:8000/health

# Windows (PowerShell)
ping 192.168.0.10
curl.exe http://192.168.0.10:8000/health
```

**Resultado esperado:** `{"status":"ok"}`.

Se esse passo falhar, não adianta executar os clientes — resolva primeiro a rede/firewall
(ver seção 6).

---

## 3. Preparar os clientes no Computador B

Copie para o Computador B apenas:

```text
client-js/
client-java/
```

### 3.1. Cliente JavaScript

Requisito: **Node.js 18+** (usa `fetch` nativo).

```bash
node --version
node client-js/client.js http://192.168.0.10:8000
```

Saída esperada:

```text
Cliente JavaScript - API em http://192.168.0.10:8000

1 - Criar partida
2 - Listar partidas
...
```

### 3.2. Cliente Java

Requisito: **JDK 16+** (usa `java.net.http.HttpClient`).

```bash
java -version
javac -d client-java/out client-java/src/ClientMain.java
java -cp client-java/out ClientMain http://192.168.0.10:8000
```

Saída esperada:

```text
Cliente Java - API em http://192.168.0.10:8000
```

> O argumento da URL é opcional apenas quando se usa `127.0.0.1`; em teste entre
> máquinas ele é **obrigatório** e deve apontar para o IP do servidor.

---

## 4. Roteiro funcional entre as duas máquinas

Execute as ações alternando os dois clientes para comprovar que o estado é compartilhado
pelo servidor.

### 4.1. Criar partida pelo cliente Java (Computador B)

No menu Java, opção `1`:

```text
ID da partida: 1
Time mandante: Ceará
Time visitante: Fortaleza
```

**Esperado:** `Partida #1 criada: Ceará x Fortaleza` e, no terminal do servidor,
uma requisição `POST /matches HTTP/1.1" 201`.

### 4.2. Listar a partida pelo cliente JavaScript (Computador B)

No menu JS, opção `2`.

**Esperado:**

```text
--- Partidas Cadastradas ---
Partida #1: Ceará 0 x 0 Fortaleza
```

### 4.3. Registrar um gol pelo cliente JavaScript

Opção `4`:

```text
ID da partida: 1
ID do evento: 1
Tipo (GOL/CARD/END): GOL
Descrição: Gol de cabeça após escanteio aos 18 minutos
Time que marcou: Ceará
```

**Esperado:** `Evento #1 [GOL] registrado na partida #1: ...`

### 4.4. Consultar o placar pelo cliente Java

Opção `3`, partida `1`.

**Esperado:** `Placar (Partida #1): Ceará 1 x 0 Fortaleza`.

### 4.5. Registrar cartão e fim de jogo

No cliente Java, opção `4`, evento `2`, tipo `CARD`, e depois evento `3`, tipo `END`.

### 4.6. Conferir eventos e notificações nos dois clientes

- Opção `5` (eventos) em ambos: os **3 eventos** devem aparecer, com data/hora local
  de cada cliente.
- Opção `6` (notificações) em ambos: `MATCH_CREATED`, `GOL`, `CARD` e `END`, da mais
  recente para a mais antiga.

### 4.7. Confirmar persistência no servidor

No Computador A:

```bash
cat server/data/matches.csv
cat server/data/events.csv
```

**Esperado:** a partida com placar atualizado e as três linhas de eventos gravadas.
Reinicie a API e repita a opção `2`/`5` no cliente: os dados devem continuar lá.

---

## 5. Testes automatizados (opcional, no servidor)

No Computador A, com o `venv` ativo:

```bash
python3 -m pytest -q
```

A suíte usa `TestClient` localmente, portanto **não** valida a conectividade entre as
máquinas — para isso vale o roteiro da seção 4.

---

## 6. Diagnóstico de problemas

| Sintoma no cliente | Causa provável | Solução |
| --- | --- | --- |
| `ECONNREFUSED` / `Connection refused` no cliente | Servidor iniciado com `127.0.0.1` ou parado | Reiniciar com `--host 0.0.0.0`; conferir `curl` no servidor |
| `fetch failed` / `ConnectException` com timeout | Firewall bloqueando a porta 8000 ou IP errado | Liberar 8000 no firewall do servidor; confirmar o IP com `ipconfig`/`ip addr` |
| `curl` local funciona, remoto não | Firewall ou redes diferentes (ex.: uma no Wi-Fi e outra no cabo/visitantes) | Liberar a porta; colocar as máquinas na mesma rede; desativar isolamento de clientes no roteador |
| `404 Not Found` ao consultar partida | Partida não existe (IDs são por servidor, não por cliente) | Criar a partida antes; conferir o ID usado |
| `409 Conflict` ao criar partida | `match_id` já cadastrado | Usar outro ID ou consultar a partida existente |
| `400 Bad Request` ao registrar evento | Tipo diferente de `GOL`/`CARD`/`END`, ou `team` ausente em `GOL` | Corrigir os campos no menu do cliente |
| `Connection timed out` mesmo com firewall liberado | Antivírus/rede corporativa bloqueando, ou IP fora da faixa local | Testar com `ping`; usar IP da rede local; liberar a porta no antivírus |
| `Address already in use` no servidor | Porta 8000 ocupada | Encerrar o processo antigo ou usar `--port 8001` (e atualizar a URL nos clientes) |

### Comandos úteis de verificação

No servidor:

```bash
ss -ltnp | grep 8000        # Linux: confirma que escuta em 0.0.0.0:8000
```

No cliente:

```bash
curl -v http://192.168.0.10:8000/health
```

O `-v` mostra se a conexão TCP foi estabelecida (indica firewall) ou recusada
(indica serviço ausente/amarrado em localhost).

---

## 7. Checklist final

- [ ] Servidor iniciado com `--host 0.0.0.0 --port 8000`.
- [ ] Porta 8000 liberada no firewall do servidor.
- [ ] `curl http://<IP-DO-SERVIDOR>:8000/health` retorna `{"status":"ok"}` no cliente.
- [ ] Cliente JS e cliente Java apontam para `http://<IP-DO-SERVIDOR>:8000`.
- [ ] Partida criada em um cliente aparece no outro.
- [ ] Gol registrado em um cliente altera o placar visto no outro.
- [ ] Eventos e notificações visíveis nos dois clientes.
- [ ] CSVs atualizados somente no computador servidor.
