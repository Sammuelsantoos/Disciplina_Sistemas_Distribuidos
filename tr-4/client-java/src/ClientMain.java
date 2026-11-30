import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class ClientMain {
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .build();

    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm:ss")
            .withZone(ZoneId.systemDefault());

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

                    HttpResult res = request(baseUrl + "/matches", "POST", body);
                    if (isSuccess(res)) {
                        System.out.printf("Partida #%s criada: %s x %s%n",
                                getVal(res.body, "match_id"),
                                getVal(res.body, "home_team"),
                                getVal(res.body, "away_team"));
                    } else {
                        printError(res);
                    }

                } else if (option.equals("2")) {
                    HttpResult res = request(baseUrl + "/matches", "GET", null);
                    if (isSuccess(res)) {
                        List<String> items = splitJsonObjects(res.body);
                        if (items.isEmpty()) {
                            System.out.println("Nenhuma partida cadastrada.");
                        } else {
                            System.out.println("\n--- Partidas Cadastradas ---");
                            for (String item : items) {
                                System.out.printf("Partida #%s: %s %s x %s %s%n",
                                        getVal(item, "match_id"),
                                        getVal(item, "home_team"),
                                        getVal(item, "home_score"),
                                        getVal(item, "away_score"),
                                        getVal(item, "away_team"));
                            }
                        }
                    } else {
                        printError(res);
                    }

                } else if (option.equals("3")) {
                    System.out.print("ID da partida: ");
                    String id = input.nextLine().trim();
                    HttpResult res = request(baseUrl + "/matches/" + id + "/score", "GET", null);
                    if (isSuccess(res)) {
                        System.out.printf("Placar (Partida #%s): %s %s x %s %s%n",
                                getVal(res.body, "match_id"),
                                getVal(res.body, "home_team"),
                                getVal(res.body, "home_score"),
                                getVal(res.body, "away_score"),
                                getVal(res.body, "away_team"));
                    } else {
                        printError(res);
                    }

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

                    HttpResult res = request(baseUrl + "/matches/" + matchId + "/events", "POST", body);
                    if (isSuccess(res)) {
                        System.out.printf("Evento #%s [%s] registrado na partida #%s: %s%n",
                                getVal(res.body, "event_id"),
                                getVal(res.body, "event_type"),
                                getVal(res.body, "match_id"),
                                getVal(res.body, "description"));
                    } else {
                        printError(res);
                    }

                } else if (option.equals("5")) {
                    System.out.print("ID da partida: ");
                    String id = input.nextLine().trim();
                    HttpResult res = request(baseUrl + "/matches/" + id + "/events", "GET", null);
                    if (isSuccess(res)) {
                        List<String> items = splitJsonObjects(res.body);
                        if (items.isEmpty()) {
                            System.out.println("Nenhum evento registrado para esta partida.");
                        } else {
                            System.out.println("\n--- Eventos da Partida #" + id + " ---");
                            for (String item : items) {
                                String time = formatTime(getVal(item, "timestamp"));
                                System.out.printf("[%s] #%s (%s) - %s%n",
                                        time,
                                        getVal(item, "event_id"),
                                        getVal(item, "event_type"),
                                        getVal(item, "description"));
                            }
                        }
                    } else {
                        printError(res);
                    }

                } else if (option.equals("6")) {
                    HttpResult res = request(baseUrl + "/notifications", "GET", null);
                    if (isSuccess(res)) {
                        List<String> items = splitJsonObjects(res.body);
                        if (items.isEmpty()) {
                            System.out.println("Nenhuma notificação disponível.");
                        } else {
                            System.out.println("\n--- Notificações ---");
                            for (String item : items) {
                                String time = formatTime(getVal(item, "timestamp"));
                                System.out.printf("[%s] [%s] %s%n",
                                        time,
                                        getVal(item, "notification_type"),
                                        getVal(item, "message"));
                            }
                        }
                    } else {
                        printError(res);
                    }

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
            builder.header("Content-Type", "application/json").method(method,
                    HttpRequest.BodyPublishers.ofString(body));
        } else {
            builder.method(method, HttpRequest.BodyPublishers.noBody());
        }
        HttpResponse<String> response = HTTP.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        return new HttpResult(response.statusCode(), response.body());
    }

    private static boolean isSuccess(HttpResult res) {
        return res.status >= 200 && res.status < 300;
    }

    private static void printError(HttpResult res) {
        String detail = getVal(res.body, "detail");
        if (!detail.isEmpty()) {
            System.out.println("Aviso: " + detail);
        } else {
            System.out.println("Falha na requisição (Código " + res.status + ").");
        }
    }

        private static List<String> splitJsonObjects(String jsonArray) {
        List<String> objects = new ArrayList<>();
        Matcher matcher = Pattern.compile("\\{[^{}]*\\}").matcher(jsonArray);
        while (matcher.find()) {
            objects.add(matcher.group());
        }
        return objects;
    }

    private static String getVal(String jsonObj, String key) {
        Matcher matcher = Pattern.compile("\"" + key + "\"\\s*:\\s*(?:\"([^\"]*)\"|([^,}\\]]+))").matcher(jsonObj);
        if (matcher.find()) {
            String strVal = matcher.group(1);
            if (strVal != null) {
                return strVal;
            }
            String rawVal = matcher.group(2).trim();
            return rawVal.equals("null") ? "" : rawVal;
        }
        return "";
    }

    private static String formatTime(String epochStr) {
        try {
            long epoch = Long.parseLong(epochStr);
            return TIME_FMT.format(Instant.ofEpochSecond(epoch));
        } catch (NumberFormatException e) {
            return epochStr;
        }
    }

    private static String json(String value) {
        return "\"" + value.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n") + "\"";
    }

    private record HttpResult(int status, String body) {}
}
