const readline = require("readline");

const baseUrl = process.argv[2] || "http://127.0.0.1:8000";

function formatTime(epochSeconds) {
  if (!epochSeconds) return "";
  return new Date(epochSeconds * 1000).toLocaleString("pt-BR");
}

async function request(path, options = {}) {
  const response = await fetch(baseUrl + path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = Array.isArray(body?.detail)
      ? body.detail.map((err) => err.msg).join(", ")
      : body?.detail;
    throw new Error(detail || `Falha na requisição (Código ${response.status})`);
  }
  return body;
}

const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
const ask = (question) => new Promise((resolve) => rl.question(question, resolve));

async function main() {
  console.log(`Cliente JavaScript - API em ${baseUrl}`);
  while (true) {
    console.log("\n1 - Criar partida");
    console.log("2 - Listar partidas");
    console.log("3 - Consultar placar");
    console.log("4 - Registrar evento");
    console.log("5 - Consultar eventos");
    console.log("6 - Consultar notificações");
    console.log("0 - Sair");

    const option = (await ask("Opção: ")).trim();
    try {
      if (option === "1") {
        const match_id = Number(await ask("ID da partida: "));
        const home_team = await ask("Time mandante: ");
        const away_team = await ask("Time visitante: ");
        const match = await request("/matches", {
          method: "POST",
          body: JSON.stringify({ match_id, home_team, away_team }),
        });
        console.log(`Partida #${match.match_id} criada: ${match.home_team} x ${match.away_team}`);

      } else if (option === "2") {
        const matches = await request("/matches");
        if (matches.length === 0) {
          console.log("Nenhuma partida cadastrada.");
        } else {
          console.log("\n--- Partidas Cadastradas ---");
          for (const m of matches) {
            console.log(`Partida #${m.match_id}: ${m.home_team} ${m.home_score} x ${m.away_score} ${m.away_team}`);
          }
        }

      } else if (option === "3") {
        const matchId = (await ask("ID da partida: ")).trim();
        const score = await request(`/matches/${matchId}/score`);
        console.log(`Placar (Partida #${score.match_id}): ${score.home_team} ${score.home_score} x ${score.away_score} ${score.away_team}`);

      } else if (option === "4") {
        const matchId = (await ask("ID da partida: ")).trim();
        const event_id = Number(await ask("ID do evento: "));
        const event_type = (await ask("Tipo (GOL/CARD/END): ")).trim().toUpperCase();
        const description = await ask("Descrição: ");
        const team = event_type === "GOL" ? await ask("Time que marcou: ") : null;
        const player = event_type === "CARD" ? await ask("Jogador: ") : null;

        const ev = await request(`/matches/${matchId}/events`, {
          method: "POST",
          body: JSON.stringify({ event_id, event_type, description, team, player }),
        });
        console.log(`Evento #${ev.event_id} [${ev.event_type}] registrado na partida #${ev.match_id}: ${ev.description}`);

      } else if (option === "5") {
        const matchId = (await ask("ID da partida: ")).trim();
        const events = await request(`/matches/${matchId}/events`);
        if (events.length === 0) {
          console.log("Nenhum evento registrado para esta partida.");
        } else {
          console.log(`\n--- Eventos da Partida #${matchId} ---`);
          for (const ev of events) {
            console.log(`[${formatTime(ev.timestamp)}] #${ev.event_id} (${ev.event_type}) - ${ev.description}`);
          }
        }

      } else if (option === "6") {
        const notifications = await request("/notifications");
        if (notifications.length === 0) {
          console.log("Nenhuma notificação disponível.");
        } else {
          console.log("\n--- Notificações ---");
          for (const n of notifications) {
            console.log(`[${formatTime(n.timestamp)}] [${n.notification_type}] ${n.message}`);
          }
        }

      } else if (option === "0") {
        break;
      } else {
        console.log("Opção inválida.");
      }
    } catch (error) {
      console.log(`Aviso: ${error.message}`);
    }
  }
  rl.close();
}

main();
