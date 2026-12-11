using System.Collections.Frozen;
using System.Collections.Immutable;
using System.Text.Json;

namespace Nesting;

internal sealed class Piece
{
    public string Id { get; }
    public int Quantity { get; }
    public double Radius { get; }
    public bool IsCircle => Radius > 0;
    public ImmutableArray<Point> Original { get; }
    public ImmutableArray<Point> Local { get; }
    public double Area { get; }

    internal Piece(string id, int quantity, double radius, Point[] vertices)
    {
        (Id, Quantity, Radius) = (id, quantity, radius);
        Original = vertices.ToImmutableArray();
        Local = vertices.Select(v => v - vertices[0]).ToImmutableArray();
        Area = IsCircle ? Math.PI * radius * radius : Geometry.PolygonArea(vertices);
        if (!(Area > 0) || !double.IsFinite(Area)) throw new InvalidDataException("Unrepresentable area.");
    }

    // Anchor is the world position of input vertex zero (the center for circles).
    public Point[] Place(Point anchor, double radians)
    {
        var (sin, cos) = Math.SinCos(radians);
        return Local.Select(p => anchor + p.Rotate(sin, cos)).ToArray();
    }
}

internal sealed class Problem
{
    public const double Epsilon = 1e-6;
    public Box Sheet { get; }
    public ImmutableArray<Piece> Types { get; }
    public FrozenDictionary<string, int> Index { get; }
    public double SetArea { get; }
    // Null disables pruning when the integer bound cannot be represented.
    public long? UpperBound { get; }

    private Problem(int length, int width, Piece[] types)
    {
        Sheet = new(0, 0, length, width);
        Types = types.ToImmutableArray();
        Index = types.Select((p, i) => KeyValuePair.Create(p.Id, i)).ToFrozenDictionary(StringComparer.Ordinal);
        double lower = 0;
        foreach (var p in types)
        {
            SetArea += p.Area * p.Quantity;
            double area = p.IsCircle
                ? Math.BitDecrement(Math.BitDecrement(Math.BitDecrement(Math.PI) * p.Radius) * p.Radius)
                : Math.BitDecrement(p.Area);
            lower = Math.BitDecrement(lower + Math.BitDecrement(area * p.Quantity));
        }
        if (!double.IsFinite(SetArea)) throw new InvalidDataException("Unrepresentable total set area.");
        // Round the tolerated sheet area upward and the consumed area downward.
        double sheetUpper = Math.BitIncrement(Math.BitIncrement(length + 2 * Epsilon) * Math.BitIncrement(width + 2 * Epsilon));
        double limit = Math.BitIncrement(sheetUpper / lower);
        if (lower > 0 && limit >= 0 && limit < Math.ScaleB(1, 63)) UpperBound = (long)Math.Floor(limit);
    }

    internal static JsonElement Field(JsonElement obj, string name)
    {
        if (obj.ValueKind != JsonValueKind.Object || !obj.TryGetProperty(name, out var v))
            throw new InvalidDataException($"Missing {name}.");
        return v;
    }
    private static int Positive(JsonElement e)
    {
        if (e.ValueKind != JsonValueKind.Number || !e.TryGetInt32(out var n) || n <= 0)
            throw new InvalidDataException("Expected a positive integer.");
        return n;
    }
    // Sheet dimensions and radii measure integer millimetres. JSON writers
    // can represent the same measurement as 4000, 4000.0 or 4e3.
    private static double Millimetres(JsonElement e)
    {
        if (e.ValueKind != JsonValueKind.Number || !e.TryGetDouble(out var n) ||
            !double.IsFinite(n) || n <= 0 || Math.Truncate(n) != n)
            throw new InvalidDataException("Expected a positive integral millimetre measurement.");
        return n;
    }
    internal static Point ReadPoint(JsonElement pair)
    {
        double Number(JsonElement v) => v.ValueKind == JsonValueKind.Number && v.TryGetDouble(out double n) && double.IsFinite(n)
            ? n : throw new InvalidDataException("Expected a finite coordinate.");
        if (pair.ValueKind != JsonValueKind.Array || pair.GetArrayLength() != 2) throw new InvalidDataException("Expected [x,y].");
        return new(Number(pair[0]), Number(pair[1]));
    }

    public static Problem Parse(ReadOnlyMemory<byte> bytes, Deadline? deadline = null)
    {
        using var doc = JsonDocument.Parse(bytes);
        var root = doc.RootElement;
        double l = Millimetres(Field(root, "L")), w = Millimetres(Field(root, "W"));
        if (l > int.MaxValue || w > int.MaxValue) throw new InvalidDataException("Sheet dimension exceeds supported range.");
        var pieces = Field(root, "pieces");
        if (pieces.ValueKind != JsonValueKind.Array || pieces.GetArrayLength() is < 1 or > 30)
            throw new InvalidDataException("Expected 1 to 30 piece types.");
        var ids = new HashSet<string>(StringComparer.Ordinal);
        var types = new List<Piece>();
        int total = 0;
        foreach (var p in pieces.EnumerateArray())
        {
            deadline?.Check();
            var field = Field(p, "id");
            if (field.ValueKind != JsonValueKind.String || !ids.Add(field.GetString()!))
                throw new InvalidDataException("Expected a unique string piece id.");
            string id = field.GetString()!;
            int quantity = Positive(Field(p, "quantity"));
            if (quantity > 40 - total) throw new InvalidDataException("Set exceeds 40 pieces.");
            total += quantity;
            bool circle = p.TryGetProperty("radius", out var r);
            if (circle == p.TryGetProperty("vertices", out var vertices))
                throw new InvalidDataException("Expected exactly one shape.");
            Point[] ring = [];
            if (!circle)
            {
                if (vertices.ValueKind != JsonValueKind.Array || vertices.GetArrayLength() is < 3 or > 256)
                    throw new InvalidDataException("Expected 3 to 256 polygon vertices.");
                ring = vertices.EnumerateArray().Select(ReadPoint).ToArray();
                Geometry.CheckSimple(ring);
            }
            types.Add(new Piece(id, quantity, circle ? Millimetres(r) : 0, ring));
        }
        return new Problem((int)l, (int)w, types.ToArray());
    }
}
