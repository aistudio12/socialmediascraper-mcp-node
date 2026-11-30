// MIT. Official service: https://socialmediascraper.org/
// Client-only local stdio verification; synthetic parameters, no LLM or API key.
using System.Text.Json;
using ModelContextProtocol.Client;
using ModelContextProtocol.Protocol;

if (args.Length != 3) throw new ArgumentException("Pass: <node executable> <installed cli.js> <deny_network.mjs>");
using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(60));
var transport = new StdioClientTransport(new StdioClientTransportOptions {
    Name = "SocialMediaScraper offline preview",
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
var names = (await client.ListToolsAsync(cancellationToken: deadline.Token)).Select(t => t.Name).Order().ToArray();
Check(names.SequenceEqual(new[]{"execute_request","inspect_operation","preview_request","search_operations"}), "four tools");
async Task<(CallToolResult,JsonElement)> Call(string tool, Dictionary<string,object?> input) {
    var result=await client.CallToolAsync(tool,input,cancellationToken:deadline.Token);
    var text=result.Content.OfType<TextContentBlock>().Single().Text;
    return (result,JsonSerializer.Deserialize<JsonElement>(text));
}
var (_,catalog)=await Call("search_operations",new(){["limit"]=1});
Check(catalog.GetProperty("total").GetInt32()==197,"catalog");
var (_,schema)=await Call("inspect_operation",new(){["operation_id"]="tiktok_profile"});
Check(schema.GetProperty("input_schema").GetProperty("properties").TryGetProperty("handle",out _),"input schema");
Dictionary<string,object?> Input(bool invalid=false)=>new(){["operation_id"]="tiktok_profile",["parameters"]=invalid?new Dictionary<string,object?>{["handle"]="example_creator",["unexpected_field"]=true}:new Dictionary<string,object?>{["handle"]="example_creator"},["idempotency_key"]="csharp-synthetic-offline-001"};
var (previewResult,preview)=await Call("preview_request",Input());
Check(previewResult.IsError!=true && !preview.GetProperty("request_sent").GetBoolean(),"offline preview");
var (badResult,bad)=await Call("preview_request",Input(true));
Check(badResult.IsError==true && bad.TryGetProperty("error",out _),"invalid field rejected");
var execution=Input();execution["confirm_paid_request"]=true;execution["confirmed_unit_usd"]=preview.GetProperty("estimated_unit_usd").GetString();execution["confirmed_price_version"]=preview.GetProperty("price_version").GetString();
var (deniedResult,denied)=await Call("execute_request",execution);
Check(deniedResult.IsError==true && denied.GetProperty("error").GetString()!.Contains("disabled",StringComparison.OrdinalIgnoreCase),"execution remains disabled");
Console.WriteLine(JsonSerializer.Serialize(new {tools=names,catalog_operations=197,inspection_passed=true,preview_request_sent=false,invalid_input_rejected=true,execution_disabled=true,llm_calls=0,provider_calls=0,paid_calls=0},new JsonSerializerOptions{WriteIndented=true}));
static void Check(bool value,string name){if(!value)throw new InvalidOperationException("Check failed: "+name);}
