const readline = require("readline");

const baseUrl = process.argv[2] || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(baseUrl + path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(body?.detail || `HTTP ${response.status}`);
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

    const option = await ask("Opção: ");
    try {
      if (option === "1") {
        const match_id = Number(await ask("ID da partida: "));
        const home_team = await ask("Time mandante: ");
        const away_team = await ask("Time visitante: ");
        console.log(await request("/matches", { method: "POST", body: JSON.stringify({ match_id, home_team, away_team }) }));
      } else if (option === "2") {
        console.log(await request("/matches"));
      } else if (option === "3") {
        const matchId = await ask("ID da partida: ");
        console.log(await request(`/matches/${matchId}/score`));
      } else if (option === "4") {
        const matchId = await ask("ID da partida: ");
        const event_id = Number(await ask("ID do evento: "));
        const event_type = (await ask("Tipo (GOL/CARD/END): ")).trim().toUpperCase();
        const description = await ask("Descrição: ");
        const team = event_type === "GOL" ? await ask("Time que marcou: ") : null;
        const player = event_type === "CARD" ? await ask("Jogador: ") : null;
        console.log(await request(`/matches/${matchId}/events`, {
          method: "POST",
          body: JSON.stringify({ event_id, event_type, description, team, player }),
        }));
      } else if (option === "5") {
        const matchId = await ask("ID da partida: ");
        console.log(await request(`/matches/${matchId}/events`));
      } else if (option === "6") {
        console.log(await request("/notifications"));
      } else if (option === "0") {
        break;
      } else {
        console.log("Opção inválida.");
      }
    } catch (error) {
      console.error(`Erro: ${error.message}`);
    }
  }
  rl.close();
}

main();
