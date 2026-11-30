# Relatório – Trabalho 4: Componentes, Web Services (WS) e API

**Instituição:** Universidade Federal do Ceará – Campus de Quixadá  
**Disciplina:** QXD0043 – Sistemas Distribuídos  
**Professor:** Rafael Braga  

---

## 1. Objetivo

Este trabalho tem como objetivo reimplementar o sistema distribuído de notificações esportivas desenvolvido no Trabalho 2 na forma de um **Web Service RESTful**. A comunicação entre clientes e servidor ocorre exclusivamente via protocolo HTTP no modelo requisição/resposta com representação de dados em JSON, eliminando o uso manual de sockets TCP ou RMI.

---

## 2. Arquitetura e Separação de Projetos

Atendendo aos requisitos da especificação, o sistema foi estruturado com total independência entre o processo servidor e os projetos clientes, utilizando três linguagens de programação distintas:

- **Servidor (`server/`):** Implementado em **Python** com o framework **FastAPI** e executado pelo servidor ASGI **Uvicorn**.
- **Cliente 1 (`client-js/`):** Implementado em **JavaScript** (Node.js) utilizando a API nativa `fetch` para consumo dos endpoints REST.
- **Cliente 2 (`client-java/`):** Implementado em **Java** utilizando `java.net.http.HttpClient` (HTTP/1.1) para comunicação com a API.

### Objetos Distribuídos no Servidor

No lado servidor, a lógica de negócio foi dividida em **3 (três) objetos distribuídos** desacoplados e expostos por meio das rotas HTTP:

1. **`MatchService`:** Responsável pelo ciclo de vida das partidas, validação de equipes, atualização de placares e persistência em `matches.csv`.
2. **`EventService`:** Responsável pelo registro e consulta de eventos esportivos (`GOL`, `CARD` e `END`), acionando a atualização de placar no `MatchService` e persistindo os registros em `events.csv`.
3. **`NotificationService`:** Responsável por registrar e disponibilizar o histórico de notificações geradas automaticamente a cada criação de partida ou registro de evento.

---

## 3. Operações Remotas e Mapeamento REST

As operações remotas anteriormente invocadas via RPC/RMI no Trabalho 2 foram convertidas em recursos RESTful padronizados, com validação automática de entrada e saída por meio de esquemas **Pydantic** (`schemas/`) e documentação interativa OpenAPI disponível em `/docs`:

| Operação Original (Trabalho 2) | Método HTTP | Endpoint REST | Descrição |
| :--- | :--- | :--- | :--- |
| Verificação de disponibilidade | `GET` | `/health` | Verifica se o servidor está ativo (`{"status": "ok"}`). |
| `create_match` | `POST` | `/matches` | Cadastra uma nova partida e emite notificação `MATCH_CREATED`. |
| `list_matches` | `GET` | `/matches` | Lista todas as partidas cadastradas e seus placares. |
| `get_match` | `GET` | `/matches/{match_id}` | Consulta os dados de uma partida específica. |
| `get_score` | `GET` | `/matches/{match_id}/score` | Retorna o placar atualizado da partida informada. |
| `register_event` | `POST` | `/matches/{match_id}/events` | Registra um evento (`GOL`, `CARD` ou `END`) e notifica. |
| `get_events` | `GET` | `/matches/{match_id}/events` | Lista todos os eventos registrados para uma partida. |
| `list_notifications` | `GET` | `/notifications` | Retorna as notificações emitidas ordenadas da mais recente para a mais antiga. |

---

## 4. Persistência em CSV, Streams e Concorrência

- **Persistência e Streams:** Mantendo a estrutura de domínio do Trabalho 2, as entidades `Match`, `MatchEvent`, `GoalEvent` e `CardEvent` (`models/`) realizam a serialização e desserialização textual. A leitura e a gravação incremental do histórico de eventos são executadas por meio de `MatchEventInputStream` e `MatchEventOutputStream` (`streams/`) no arquivo `server/data/events.csv`, enquanto o estado das partidas é mantido em `server/data/matches.csv`.
- **Controle de Concorrência:** Como o servidor atende requisições simultâneas de múltiplos clientes (Java e JavaScript), os três serviços (`MatchService`, `EventService` e `NotificationService`) protegem suas estruturas em memória e operações de escrita em disco utilizando travas reentrantes (`threading.RLock`), evitando condições de corrida.

---

## 5. Interação Cliente-Servidor e Conclusão

Durante os testes de integração e interação entre a dupla, o servidor Python foi executado de forma independente enquanto os clientes em Java e JavaScript realizavam operações concorrentes de criação de partidas, envio de eventos e consulta de placares/notificações.

A migração de sockets/RMI para uma API Web REST demonstrou ganhos significativos em interoperabilidade, padronização de contratos (HTTP/JSON + OpenAPI) e facilidade de integração entre diferentes linguagens sem a necessidade de gerenciar protocolos binários ou conexões persistentes manualmente.
