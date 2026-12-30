using System.Text.Json;

// Typed consumer oracle: do not decode int64 IDs through double or a dynamic
// object map. Decimal is exact for this fixture, raw token retained as well.
static void Require(bool ok, string reason) {
    if (!ok) throw new InvalidDataException(reason);
}
static byte[] Bounded(string path) {
    using var stream = File.OpenRead(path);
    Require(stream.Length <= 4096, "fixture exceeds bound");
    var bytes = new byte[4097];
    var total = 0;
    while (total < bytes.Length) {
        var count = stream.Read(bytes, total, bytes.Length - total);
        if (count == 0) break;
        total += count;
    }
    Require(total <= 4096, "fixture exceeds bound");
    return bytes[..total];
}
static void Verify(string path, bool server) {
    var raw = Bounded(path);
    using var doc = JsonDocument.Parse(raw, new JsonDocumentOptions { MaxDepth = 4 });
    var root = doc.RootElement;
    Require(root.ValueKind == JsonValueKind.Array && root.GetArrayLength() == 1, "one row expected");
    var row = root[0];
    Require(row.ValueKind == JsonValueKind.Object, "object expected");
    var fields = new HashSet<string>(StringComparer.Ordinal) {"id", "name", "rate", "tags", "ids"};
    if (server) fields.Add("secret");
    foreach (var field in row.EnumerateObject()) Require(fields.Remove(field.Name), "unknown or duplicate field");
    Require(fields.Count == 0, "missing fields");
    Require(row.GetProperty("id").GetInt64() == long.MaxValue, "ID precision lost");
    Require(row.GetProperty("name").GetString() == "Tea\tCup\n\"quoted\"", "quoted TSV text differs");
    var rate = row.GetProperty("rate");
    Require(rate.GetRawText() == "0.10000000000000000001" && rate.GetDecimal() == 0.10000000000000000001m, "decimal token differs");
    var tags = row.GetProperty("tags");
    Require(tags.GetArrayLength() == 2 && tags[0].GetString() == "a,b" && tags[1].GetString() == "", "string array differs");
    var ids = row.GetProperty("ids");
    Require(ids.GetArrayLength() == 2 && ids[0].GetInt64() == long.MinValue && ids[1].GetInt64() == long.MaxValue, "int64 array differs");
    if (server) Require(row.GetProperty("secret").GetString() == "SERVER_MARKER", "server field lost");
    else Require(!row.TryGetProperty("secret", out _) && !System.Text.Encoding.UTF8.GetString(raw).Contains("SERVER_MARKER", StringComparison.Ordinal), "client projection leaked server secret");
}
Require(args.Length == 2, "usage: ConfigInterop client.json server.json");
Verify(args[0], false); Verify(args[1], true);
Console.WriteLine("C# exact typed JSON consumer parity: 2/2");
