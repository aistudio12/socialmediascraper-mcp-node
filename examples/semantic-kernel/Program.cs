// MIT. Official service: https://socialmediascraper.org/
// Existing Semantic Kernel client example; no model or Microsoft Agent Framework run.
using System.Text.Json;
using System.Diagnostics.Tracing;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;
using Microsoft.SemanticKernel;

if (args.Length != 3) throw new ArgumentException("Pass: <node executable> <installed cli.js> <deny_network.mjs>");
using var network = new ManagedNetworkEvents();
using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(60));
var transport = new StdioClientTransport(new StdioClientTransportOptions {
    Name = "SocialMediaScraper Kernel planning",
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
var tools = await client.ListToolsAsync(cancellationToken: deadline.Token);
Check(tools.Count == 4, "four advertised MCP tools");
var allowed = new HashSet<string>{"search_operations","inspect_operation","preview_request"};
var kernel = Kernel.CreateBuilder().Build();
var plugin = kernel.Plugins.AddFromFunctions("SocialMediaScraper", tools.Where(t => allowed.Contains(t.Name)).Select(t => t.AsKernelFunction()));
Check(plugin.Count() == 3, "three registered planning functions");
Check(!plugin.Any(f => f.Name == "execute_request"), "execution function is not registered");
bool toolErrorEnvelopeSeen=false;
async Task<JsonElement> Call(string name, Dictionary<string,object?> input) {
    var result = await kernel.InvokeAsync(plugin[name],new KernelArguments(input),deadline.Token);
    object? value=result.GetValue<object>();
    if(value is Microsoft.Extensions.AI.TextContent text) return JsonSerializer.Deserialize<JsonElement>(text.Text);
    var element=value is JsonElement json ? json : JsonSerializer.SerializeToElement(value);
    if(element.ValueKind==JsonValueKind.String) element=JsonSerializer.Deserialize<JsonElement>(element.GetString()!);
    if(element.ValueKind==JsonValueKind.Object && element.TryGetProperty("isError",out var flag) && flag.GetBoolean()) {
        toolErrorEnvelopeSeen=true;
        var texts=element.GetProperty("content").EnumerateArray().Where(b=>b.GetProperty("type").GetString()=="text").ToArray();
        Check(texts.Length==1,"one error text content block");
        return JsonSerializer.Deserialize<JsonElement>(texts[0].GetProperty("text").GetString()!);
    }
    return element;
}
var catalog=await Call("search_operations",new(){["limit"]=1});
Check(catalog.GetProperty("total").GetInt32()==197 && !catalog.GetProperty("request_sent").GetBoolean(), "catalog");
var schema=await Call("inspect_operation",new(){["operation_id"]="tiktok_profile"});
Check(schema.GetProperty("input_schema").GetProperty("properties").TryGetProperty("handle",out _), "schema");
Dictionary<string,object?> Input(bool invalid=false)=>new(){["operation_id"]="tiktok_profile",["parameters"]=invalid?new Dictionary<string,object?>{["handle"]="example_creator",["unexpected_field"]=true}:new Dictionary<string,object?>{["handle"]="example_creator"},["idempotency_key"]="kernel-synthetic-preview-001"};
var preview=await Call("preview_request",Input());
Check(!preview.GetProperty("request_sent").GetBoolean(), "offline preview");
var error=await Call("preview_request",Input(true));
bool invalidRejected=toolErrorEnvelopeSeen && error.GetProperty("error").GetString()!.Contains("schema",StringComparison.OrdinalIgnoreCase);
string errorShape="MCP isError envelope with JSON text content";
Check(invalidRejected, "unknown input rejected");
Check(network.SocketConnects==0 && network.HttpRequests==0,"no managed runtime network events");
Console.WriteLine(JsonSerializer.Serialize(new {advertised_tools=tools.Count,registered_kernel_functions=plugin.Select(f=>f.Name).Order().ToArray(),catalog_operations=197,kernel_schema_passed=true,kernel_preview_request_sent=false,invalid_input_rejected=invalidRejected,mcp_is_error_envelope_observed=toolErrorEnvelopeSeen,error_shape=errorShape,execution_function_registered=false,model_configured=false,model_calls=0,provider_calls=0,paid_calls=0,dotnet_socket_connect_events=network.SocketConnects,dotnet_http_request_events=network.HttpRequests},new JsonSerializerOptions{WriteIndented=true}));
static void Check(bool value,string name){if(!value)throw new InvalidOperationException("Check failed: "+name);}

sealed class ManagedNetworkEvents : EventListener {
    int sockets; int http;
    public int SocketConnects=>Volatile.Read(ref sockets);
    public int HttpRequests=>Volatile.Read(ref http);
    protected override void OnEventSourceCreated(EventSource source){if(source.Name is "System.Net.Sockets" or "System.Net.Http") EnableEvents(source,EventLevel.Informational);}
    protected override void OnEventWritten(EventWrittenEventArgs e){if(e.EventSource.Name=="System.Net.Sockets" && e.EventName=="ConnectStart")Interlocked.Increment(ref sockets);if(e.EventSource.Name=="System.Net.Http" && e.EventName=="RequestStart")Interlocked.Increment(ref http);}
}
