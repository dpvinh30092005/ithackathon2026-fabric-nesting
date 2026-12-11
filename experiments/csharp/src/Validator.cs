using System.Text.Json;

namespace Nesting;

internal static class Validator
{
    internal sealed record Shape(Point[] Ring, Point Center, double Radius, Box Bounds);
    private const double Gap = 1 - Problem.Epsilon;
    private static InvalidDataException Fail(string reason) => new(reason);

    public static int Check(Problem problem, ReadOnlyMemory<byte> bytes, Deadline deadline, CancellationToken token = default)
    {
        deadline.Check(token);
        using var doc = JsonDocument.Parse(bytes);
        var list = Problem.Field(doc.RootElement, "placements");
        if (list.ValueKind != JsonValueKind.Array) throw Fail("Expected a placements array.");
        var counts = new Dictionary<string, int[]>(StringComparer.Ordinal);
        var shapes = new List<Shape>();
        var index = new SpatialIndex(problem.Sheet, list.GetArrayLength());
        foreach (var entry in list.EnumerateArray())
        {
            deadline.Check(token);
            var pid = Problem.Field(entry, "piece_id");
            if (pid.ValueKind != JsonValueKind.String || !problem.Index.TryGetValue(pid.GetString()!, out int type))
                throw Fail("Unknown piece_id.");
            var sid = Problem.Field(entry, "set_id");
            if (sid.ValueKind != JsonValueKind.Number) throw Fail("Expected integer set_id.");
            string id = sid.GetRawText();
            if (id.AsSpan().IndexOfAny('.', 'e', 'E') >= 0) throw Fail("Expected integer set_id.");
            if (id == "-0") id = "0";
            if (!counts.TryGetValue(id, out var quantities)) counts[id] = quantities = new int[problem.Types.Length];
            var piece = problem.Types[type];
            if (++quantities[type] > piece.Quantity) throw Fail("Extra piece in set.");
            Shape shape = ReadShape(piece, entry);
            if (!problem.Sheet.Contains(shape.Bounds, Problem.Epsilon)) throw Fail("Outside sheet.");
            int next = shapes.Count;
            foreach (int other in index.Nearby(shape.Bounds))
            {
                deadline.Check(token);
                if (TooClose(shape, shapes[other], deadline, token))
                    throw Fail($"Clearance violation between placements {other} and {next}.");
            }
            index.Add(shape.Bounds, next);
            shapes.Add(shape);
        }
        foreach (var set in counts.Values)
        {
            deadline.Check(token);
            for (int i = 0; i < set.Length; i++) if (set[i] != problem.Types[i].Quantity) throw Fail("Incomplete set.");
        }
        deadline.Check(token);
        return counts.Count;
    }

    private static Shape ReadShape(Piece piece, JsonElement entry)
    {
        bool center = entry.TryGetProperty("center", out var c);
        bool vertices = entry.TryGetProperty("vertices", out var v);
        if (center == vertices || center != piece.IsCircle) throw Fail("Shape fields do not match piece.");
        if (center)
        {
            var p = Problem.ReadPoint(c);
            return new([], p, piece.Radius, Box.Circle(p, piece.Radius));
        }
        if (v.ValueKind != JsonValueKind.Array || v.GetArrayLength() != piece.Local.Length)
            throw Fail("Vertex count mismatch.");
        var submitted = v.EnumerateArray().Select(Problem.ReadPoint).ToArray();
        var origin = submitted[0];
        Point pMean = default, qMean = default;
        for (int i = 0; i < submitted.Length; i++)
        {
            pMean += piece.Local[i];
            qMean += submitted[i] - origin;
        }
        int n = submitted.Length;
        pMean = new(pMean.X / n, pMean.Y / n);
        qMean = new(qMean.X / n, qMean.Y / n);
        double dot = 0, cross = 0;
        for (int i = 0; i < n; i++)
        {
            var p = piece.Local[i] - pMean;
            var q = (submitted[i] - origin) - qMean;
            dot += p.X * q.X + p.Y * q.Y;
            cross += p.X * q.Y - p.Y * q.X;
        }
        var (sin, cos) = Math.SinCos(Math.Atan2(cross, dot));
        var fitted = new Point[n];
        for (int i = 0; i < n; i++)
        {
            fitted[i] = origin + (qMean + (piece.Local[i] - pMean).Rotate(sin, cos));
            var error = fitted[i] - submitted[i];
            if (!(double.Hypot(error.X, error.Y) <= Problem.Epsilon)) throw Fail("Rigid fit exceeds tolerance.");
        }
        return new(fitted, default, 0, Box.Of(fitted));
    }

    internal static bool TooClose(Shape a, Shape b, Deadline deadline, CancellationToken token)
    {
        var x = a.Bounds; var y = b.Bounds;
        if (x.Left - y.Right >= Gap || y.Left - x.Right >= Gap || x.Bottom - y.Top >= Gap || y.Bottom - x.Top >= Gap) return false;
        if (a.Radius > 0 && b.Radius > 0)
            return double.Hypot(a.Center.X - b.Center.X, a.Center.Y - b.Center.Y) < a.Radius + b.Radius + Gap;
        if (a.Radius > 0 || b.Radius > 0)
        {
            if (b.Radius > 0) (a, b) = (b, a);
            if (Inside(a.Center, b.Ring)) return true;
            for (int i = 0; i < b.Ring.Length; i++)
                if (Distance(a.Center, b.Ring[i], b.Ring[(i + 1) % b.Ring.Length]) < a.Radius + Gap) return true;
            return false;
        }
        if (Inside(a.Ring[0], b.Ring) || Inside(b.Ring[0], a.Ring)) return true;
        for (int i = 0; i < a.Ring.Length; i++)
        {
            deadline.Check(token);
            var p = a.Ring[i]; var q = a.Ring[(i + 1) % a.Ring.Length];
            for (int j = 0; j < b.Ring.Length; j++)
            {
                var r = b.Ring[j]; var s = b.Ring[(j + 1) % b.Ring.Length];
                if (Math.Min(p.X, q.X) - Math.Max(r.X, s.X) >= Gap || Math.Min(r.X, s.X) - Math.Max(p.X, q.X) >= Gap ||
                   Math.Min(p.Y, q.Y) - Math.Max(r.Y, s.Y) >= Gap || Math.Min(r.Y, s.Y) - Math.Max(p.Y, q.Y) >= Gap) continue;
                if (Geometry.Intersects(p, q, r, s) || Distance(p, r, s) < Gap || Distance(q, r, s) < Gap ||
                    Distance(r, p, q) < Gap || Distance(s, p, q) < Gap) return true;
            }
        }
        return false;
    }

    private static bool Inside(Point p, Point[] ring)
    {
        int winding = 0;
        for (int i = 0; i < ring.Length; i++)
        {
            var a = ring[i]; var b = ring[(i + 1) % ring.Length];
            if (a.Y <= p.Y && b.Y > p.Y && Geometry.Orient(a, b, p) > 0) winding++;
            if (a.Y > p.Y && b.Y <= p.Y && Geometry.Orient(a, b, p) < 0) winding--;
        }
        return winding != 0;
    }

    private static double Distance(Point p, Point a, Point b)
    {
        var v = b - a; var w = p - a;
        var length = double.Hypot(v.X, v.Y);
        if (length == 0) return double.Hypot(w.X, w.Y);
        double t = Math.Clamp(w.X * (v.X / length) + w.Y * (v.Y / length), 0, length);
        return double.Hypot(w.X - t * (v.X / length), w.Y - t * (v.Y / length));
    }
}
