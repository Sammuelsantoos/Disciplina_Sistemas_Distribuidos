# Relatório – Trabalho 4

## Objetivo

Este trabalho reimplementa o sistema distribuído de notificações esportivas do Trabalho 2 usando uma API REST. A troca de mensagens ocorre pelo HTTP com representação JSON, atendendo ao protocolo de requisição/resposta sem implementar sockets ou RMI.

## Arquitetura

O projeto possui um processo servidor independente e dois clientes implementados em linguagens diferentes da linguagem do serviço:

- servidor em Python com FastAPI;
- cliente em JavaScript executado pelo Node.js;
- cliente em Java usando `HttpClient`.

Foram distribuídos pelo menos três objetos no servidor:

1. `MatchService`, que gerencia partidas e placares;
2. `EventService`, que gerencia eventos e mantém o histórico;
3. `NotificationService`, que mantém as notificações produzidas pela aplicação.

## Operações remotas

A API permite criar e consultar partidas, obter placares, registrar eventos GOL/CARD/END e consultar notificações. A documentação OpenAPI é disponibilizada pela própria aplicação em `/docs`.

## Conversão do Trabalho 2

As chamadas RPC do Trabalho 2 foram convertidas em recursos REST. Por exemplo, `create_match` tornou-se `POST /matches`, `get_score` tornou-se `GET /matches/{id}/score` e `get_events` tornou-se `GET /matches/{id}/events`. Os dados continuam organizados pelo domínio de partidas e eventos.

## Persistência e concorrência

Os eventos são persistidos em JSON e o estado das partidas utiliza blocos `RLock` para garantir operações escritas por clientes concorrentes de forma segura.

## Conclusão

A implementação demonstra a passagem de uma arquitetura baseada em RPC manual para uma API Web padronizada, com interoperabilidade entre Python, JavaScript e Java por meio do HTTP/JSON.
