import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Scanner;

public class ClientMain {
    private static final HttpClient HTTP = HttpClient.newHttpClient();

    public static void main(String[] args) throws Exception {
        String baseUrl = args.length > 0 ? args[0] : "http://127.0.0.1:8000";
        Scanner input = new Scanner(System.in);
        System.out.println("Cliente Java - API em " + baseUrl);

        while (true) {
            System.out.println("\n1 - Criar partida");
            System.out.println("2 - Listar partidas");
            System.out.println("3 - Consultar placar");
            System.out.println("4 - Registrar evento");
            System.out.println("5 - Consultar eventos");
            System.out.println("6 - Consultar notificações");
            System.out.println("0 - Sair");
            System.out.print("Opção: ");
            String option = input.nextLine().trim();

            try {
                if (option.equals("1")) {
                    System.out.print("ID da partida: ");
                    int matchId = Integer.parseInt(input.nextLine().trim());
                    System.out.print("Time mandante: ");
                    String home = input.nextLine();
                    System.out.print("Time visitante: ");
                    String away = input.nextLine();
                    String body = String.format("{\"match_id\":%d,\"home_team\":%s,\"away_team\":%s}",
                            matchId, json(home), json(away));
                    printResult(request(baseUrl + "/matches", "POST", body));
                } else if (option.equals("2")) {
                    printResult(request(baseUrl + "/matches", "GET", null));
                } else if (option.equals("3")) {
                    System.out.print("ID da partida: ");
                    String id = input.nextLine().trim();
                    printResult(request(baseUrl + "/matches/" + id + "/score", "GET", null));
                } else if (option.equals("4")) {
                    System.out.print("ID da partida: ");
                    String matchId = input.nextLine().trim();
                    System.out.print("ID do evento: ");
                    int eventId = Integer.parseInt(input.nextLine().trim());
                    System.out.print("Tipo (GOL/CARD/END): ");
                    String type = input.nextLine().trim().toUpperCase();
                    System.out.print("Descrição: ");
                    String description = input.nextLine();
                    String team = "null";
                    String player = "null";
                    if (type.equals("GOL")) {
                        System.out.print("Time que marcou: ");
                        team = json(input.nextLine());
                    }
                    if (type.equals("CARD")) {
                        System.out.print("Jogador: ");
                        player = json(input.nextLine());
                    }
                    String body = String.format(
                            "{\"event_id\":%d,\"event_type\":%s,\"description\":%s,\"team\":%s,\"player\":%s}",
                            eventId, json(type), json(description), team, player);
                    printResult(request(baseUrl + "/matches/" + matchId + "/events", "POST", body));
                } else if (option.equals("5")) {
                    System.out.print("ID da partida: ");
                    String id = input.nextLine().trim();
                    printResult(request(baseUrl + "/matches/" + id + "/events", "GET", null));
                } else if (option.equals("6")) {
                    printResult(request(baseUrl + "/notifications", "GET", null));
                } else if (option.equals("0")) {
                    break;
                } else {
                    System.out.println("Opção inválida.");
                }
            } catch (Exception error) {
                System.out.println("Erro: " + error.getMessage());
            }
        }
        input.close();
    }

    private static HttpResult request(String url, String method, String body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url));
        if (body != null) {
            builder.header("Content-Type", "application/json").method(method, HttpRequest.BodyPublishers.ofString(body));
        } else {
            builder.method(method, HttpRequest.BodyPublishers.noBody());
        }
        HttpResponse<String> response = HTTP.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        return new HttpResult(response.statusCode(), response.body());
    }

    private static void printResult(HttpResult result) {
        System.out.println("HTTP " + result.status + ": " + result.body);
    }

    private static String json(String value) {
        return "\"" + value.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n") + "\"";
    }

    private record HttpResult(int status, String body) {}
}
