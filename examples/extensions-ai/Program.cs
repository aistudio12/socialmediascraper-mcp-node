// MIT. Official service: https://socialmediascraper.org/
// Actual AIFunction invocation, without IChatClient, a model, or a provider key.
using System.Text.Json;
using System.Diagnostics.Tracing;
using Microsoft.Extensions.AI;
using ModelContextProtocol.Client;

if (args.Length != 3) throw new ArgumentException("Pass: <node executable> <installed cli.js> <deny_network.mjs>");
using var network = new ManagedNetworkEvents();
using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(60));
var transport = new StdioClientTransport(new StdioClientTransportOptions {
    Name = "SocialMediaScraper planning AIFunctions",
    Command = Path.GetFullPath(args[0]),
    InheritEnvironmentVariables = false,
    StandardErrorLines = line => Console.Error.WriteLine(line),
    Arguments = ["--import", Path.GetFullPath(args[2]), Path.GetFullPath(args[1])],
    EnvironmentVariables = new Dictionary<string,string?> {
        ["SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS"] = "false",
        ["SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD"] = "0",
        ["SOCIALMEDIASCRAPER_API_KEY"] = ""
    }
});
await using var client = await McpClient.CreateAsync(transport, cancellationToken: deadline.Token);
var discovered = await client.ListToolsAsync(cancellationToken: deadline.Token);
Check(discovered.Count == 4, "four advertised MCP tools");
var allowed = new HashSet<string>{"search_operations","inspect_operation","preview_request"};
AIFunction[] planning = discovered.Where(t => allowed.Contains(t.Name)).Cast<AIFunction>().ToArray();
var options = new ChatOptions {Tools = planning.Cast<AITool>().ToList()};
Check(planning.Length == 3 && options.Tools!.Count == 3, "three model-facing planning definitions");
Check(options.Tools.All(t => t.Name != "execute_request"), "execution is excluded");

var returnTypes = new HashSet<string>();
async Task<(bool Error,JsonElement Body)> Invoke(string name, Dictionary<string,object?> input) {
    AIFunction function = planning.Single(f => f.Name == name);
    object? result = await function.InvokeAsync(new AIFunctionArguments(input),deadline.Token);
    returnTypes.Add(result?.GetType().FullName ?? "null");
    if (result is TextContent text) return (false,JsonSerializer.Deserialize<JsonElement>(text.Text));
    Check(result is JsonElement, "AIFunction error returns JSON MCP envelope");
    JsonElement envelope = (JsonElement)result!;
    bool error = envelope.TryGetProperty("isError",out var flag) && flag.GetBoolean();
    var content = envelope.GetProperty("content").EnumerateArray().Where(x => x.GetProperty("type").GetString() == "text").ToArray();
    Check(content.Length == 1,"one JSON text content block");
    return (error,JsonSerializer.Deserialize<JsonElement>(content[0].GetProperty("text").GetString()!));
}
var (catalogError,catalog) = await Invoke("search_operations",new(){["limit"]=1});
Check(!catalogError && catalog.GetProperty("total").GetInt32()==197 && !catalog.GetProperty("request_sent").GetBoolean(),"catalog");
var (schemaError,schema) = await Invoke("inspect_operation",new(){["operation_id"]="tiktok_profile"});
Check(!schemaError && schema.GetProperty("input_schema").GetProperty("properties").TryGetProperty("handle",out _),"schema");
Dictionary<string,object?> Input(bool invalid=false)=>new(){["operation_id"]="tiktok_profile",["parameters"]=invalid?new Dictionary<string,object?>{["handle"]="example_creator",["unexpected_field"]=true}:new Dictionary<string,object?>{["handle"]="example_creator"},["idempotency_key"]="aifunction-synthetic-preview-001"};
var (previewError,preview) = await Invoke("preview_request",Input());
Check(!previewError && !preview.GetProperty("request_sent").GetBoolean(),"offline preview");
var (invalidError,invalid) = await Invoke("preview_request",Input(true));
Check(invalidError && invalid.GetProperty("error").GetString()!.Contains("schema",StringComparison.OrdinalIgnoreCase),"MCP error is preserved through AIFunction");
Check(network.SocketConnects==0 && network.HttpRequests==0,"no managed network events");
Console.WriteLine(JsonSerializer.Serialize(new{advertised_tools=discovered.Count,planning_aifunctions=planning.Select(f=>f.Name).Order().ToArray(),chat_options_tool_count=options.Tools.Count,actual_function_return_types=returnTypes.Order().ToArray(),catalog_operations=197,schema_passed=true,preview_request_sent=false,invalid_input_error_envelope_preserved=true,execution_function_registered=false,execution_tool_called=false,chat_client_created=false,model_calls=0,provider_calls=0,paid_calls=0,dotnet_socket_connect_events=network.SocketConnects,dotnet_http_request_events=network.HttpRequests},new JsonSerializerOptions{WriteIndented=true}));
static void Check(bool value,string name){if(!value)throw new InvalidOperationException("Check failed: "+name);}
sealed class ManagedNetworkEvents : EventListener {
    int sockets; int http;
    public int SocketConnects=>Volatile.Read(ref sockets);
    public int HttpRequests=>Volatile.Read(ref http);
    protected override void OnEventSourceCreated(EventSource source){if(source.Name is "System.Net.Sockets" or "System.Net.Http")EnableEvents(source,EventLevel.Informational);}
    protected override void OnEventWritten(EventWrittenEventArgs e){if(e.EventSource.Name=="System.Net.Sockets" && e.EventName=="ConnectStart")Interlocked.Increment(ref sockets);if(e.EventSource.Name=="System.Net.Http" && e.EventName=="RequestStart")Interlocked.Increment(ref http);}
}
