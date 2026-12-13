using System.Collections.Concurrent;
using System.Diagnostics;
using Clipper2Lib;

namespace Nesting;

// All paths use the bottom-left of the uninflated bounding box as reference.
// The separate pose for output still anchors original vertex zero.
internal sealed class Rotation
{
    public int Id { get; }
    public int Type { get; }
    public double Angle { get; }
    public Box Bounds { get; }
    public double Width => Bounds.Right - Bounds.Left;
    public double Height => Bounds.Top - Bounds.Bottom;
    public double Radius { get; }
    public Rotation[]? CardinalFamily { get; set; }
    public int Quarter { get; private set; }
    private readonly Point[] ring;
    private readonly Lazy<Path64> proxy;
    public Path64 Proxy => proxy.Value;
    private readonly Lazy<Paths64?> parts;
    public Paths64? Parts => parts.Value;

    // Each family can have an arbitrary primary angle. Assigning its lowest
    // id as the reference keeps recursive cache canonicalization acyclic.
    public static void LinkQuarterTurns(Rotation[] variants)
    {
        foreach (var primary in variants)
        {
            if (primary.CardinalFamily != null) continue;
            if (primary.Radius > 0)
            {
                primary.CardinalFamily = [primary, primary, primary, primary];
                continue;
            }
            var group = new Rotation[4];
            foreach (var rotation in variants)
            {
                double steps = (rotation.Angle - primary.Angle) / (Math.PI / 2);
                int step = (int)Math.Round(steps);
                if (Math.Abs(steps - step) < 1e-10) group[(step + 4) % 4] = rotation;
            }
            if (group.Any(r => r == null)) continue;
            for (int i = 0; i < 4; i++) { group[i].Quarter = i; group[i].CardinalFamily = group; }
        }
    }

    public Rotation(Piece p, int type, double angle, int id)
    {
        Id = id; Type = type; Angle = angle; Radius = p.Radius;
        int quarter = (int)Math.Round(angle / (Math.PI / 2));
        Quarter = Math.Abs(angle - quarter * (Math.PI / 2)) < 1e-12 ? quarter % 4 : -1;
        ring = p.Place(default, angle);
        Bounds = p.IsCircle ? Box.Circle(default, p.Radius) : Box.Of(ring);
        proxy = new Lazy<Path64>(BuildProxy);
        parts = new Lazy<Paths64?>(() => ConvexParts.Split(Proxy));
    }
    private Path64 BuildProxy()
    {
        var source = ring;
        if (Radius > 0)
        {
            const int sides = 32;
            double r = Radius / Math.Cos(Math.PI / sides);
            source = Enumerable.Range(0, sides).Select(i => new Point(r * Math.Cos(i * Math.Tau / sides), r * Math.Sin(i * Math.Tau / sides))).ToArray();
        }
        var path = new Path64(source.Select(p => new Point64(Nfp.Grid(p.X - Bounds.Left), Nfp.Grid(p.Y - Bounds.Bottom))));
        // Simplification guides contact generation only. Cavities and all final
        // placements are checked against the original ordered vectors.
        if (Radius > 0 || path.Count <= 8) return path;
        var simple = Clipper.SimplifyPath(path, 1.25 * Nfp.Scale);
        if (simple.Count < 3 || simple.Count >= path.Count || !Clipper.IsPositive(simple)) return path;
        Paths64 original = [path], simplified = [simple];
        // Expand only as far as needed to enclose the source on the integer
        // grid. An inward shortcut would generate unreachable contact vertices.
        foreach (double pad in new[] { 0.0, 0.2, 0.6, 1.25 })
        {
            var outer = pad == 0 ? simplified : Clipper.InflatePaths(simplified, pad * Nfp.Scale, JoinType.Miter, EndType.Polygon);
            if (outer.Count == 1 && Clipper.Difference(original, outer, FillRule.NonZero).Count == 0)
                return outer[0];
        }
        return path;
    }
    public Placement Pose(Point lower, int set) => new(Type, set, lower - new Point(Bounds.Left, Bounds.Bottom), Angle);
    public Validator.Shape At(Point lower)
    {
        var anchor = Pose(lower, 0).Anchor;
        var vertices = new Point[ring.Length];
        for (int i = 0; i < vertices.Length; i++) vertices[i] = ring[i] + anchor;
        return new(vertices, anchor, Radius, new(lower.X, lower.Y, lower.X + Width, lower.Y + Height));
    }
}

internal sealed class Nfp
{
    internal const long Scale = 10000;
    internal static long Grid(double x) => checked((long)Math.Round(x * Scale));
    private readonly ConcurrentDictionary<(int, int), Lazy<(Paths64 Forward, Paths64 Reverse)>> cache = new();
    private long requests, builds, ticks, symmetries;
    public long Symmetries => Interlocked.Read(ref symmetries);
    public long Requests => Interlocked.Read(ref requests);
    public long Builds => Interlocked.Read(ref builds);
    public double BuildSeconds => Interlocked.Read(ref ticks) / (double)Stopwatch.Frequency;

    public Paths64 Get(Rotation fixedPart, Rotation moving, Deadline deadline, CancellationToken token)
    {
        bool reversed = fixedPart.Id > moving.Id;
        var a = reversed ? moving : fixedPart; var b = reversed ? fixedPart : moving;
        var key = (a.Id, b.Id);
        if (!cache.TryGetValue(key, out var entry))
            entry = cache.GetOrAdd(key, _ => new Lazy<(Paths64, Paths64)>(() =>
        {
            var forward = Make(a, b, deadline, token);
            var reverse = new Paths64(forward.Select(r => new Path64(r.Select(p => new Point64(-p.X, -p.Y)))));
            Interlocked.Increment(ref builds);
            return (forward, reverse);
        }));
        (Paths64 Forward, Paths64 Reverse) pair;
        try { pair = entry.Value; }
        catch (OperationCanceledException)
        {
            // A later phase may reuse this cache under a longer deadline.
            cache.TryRemove(KeyValuePair.Create(key, entry));
            throw;
        }
        Interlocked.Increment(ref requests);
        return reversed ? pair.Reverse : pair.Forward;
    }

    private Paths64 Make(Rotation a, Rotation b, Deadline deadline, CancellationToken token)
    {
        int q = a.Quarter;
        if (q > 0 && b.Quarter >= 0 && a.CardinalFamily is { } af && b.CardinalFamily is { } bf)
        {
            // NFP(RA,RB) = R NFP(A,B). Re-anchor both rotated boxes to
            // their lower left. Canonical calls always use a smaller first id.
            var ca = af[0]; var cb = bf[(b.Quarter - q + 4) % 4];
            var paths = Get(ca, cb, deadline, token);
            Point64 Turn(Point64 p) => q switch { 1 => new(-p.Y, p.X), 2 => new(-p.X, -p.Y), _ => new(p.Y, -p.X) };
            static Point64 Origin(Rotation r) => new(Grid(r.Bounds.Left), Grid(r.Bounds.Bottom));
            var shift = Turn(Origin(ca) - Origin(cb)) - Origin(a) + Origin(b);
            Interlocked.Increment(ref symmetries);
            return new Paths64(paths.Select(path => new Path64(path.Select(p => Turn(p) + shift))));
        }
        long start = Stopwatch.GetTimestamp();
        try
        {
            return a.Parts is { } ap && b.Parts is { } bp && (long)ap.Count * bp.Count <= 16
                ? BuildFromParts(ap, bp, deadline, token) : Build(a.Proxy, b.Proxy, deadline, token);
        }
        finally { Interlocked.Add(ref ticks, Stopwatch.GetTimestamp() - start); }
    }

    internal static Paths64 BuildFromParts(Paths64 a, Paths64 b, Deadline deadline, CancellationToken token)
    {
        var sums = new Paths64();
        foreach (var x in a)
            foreach (var y in b)
            {
                deadline.Check(token);
                sums.Add(ConvexParts.DifferenceHull(x, y));
            }
        return Offset(sums.Count == 1 ? sums : Clipper.Union(sums, FillRule.NonZero));
    }

    internal static Paths64 Build(Path64 a, Path64 b, Deadline deadline, CancellationToken token)
    {
        // Boundary convolution in small groups, followed by the two translated
        // interiors. The latter remove spurious central holes of edge-only sums.
        var negative = new Path64(b.Select(p => new Point64(-p.X, -p.Y)));
        var strips = new Paths64 { Clipper.TranslatePath(a, -b[0].X, -b[0].Y), Clipper.TranslatePath(negative, a[0].X, a[0].Y) };
        for (int i = 0; i < a.Count; i += 2)
        {
            deadline.Check(token);
            var quads = new Paths64();
            for (int k = i; k < Math.Min(i + 2, a.Count); k++)
            {
                var p = a[k]; var q = a[(k + 1) % a.Count];
                for (int j = 0; j < b.Count; j++)
                {
                    var u = negative[j]; var v = negative[(j + 1) % b.Count];
                    Path64 quad = [p + u, q + u, q + v, p + v];
                    double area = Clipper.Area(quad);
                    if (area == 0) continue;
                    if (area < 0) quad.Reverse();
                    quads.Add(quad);
                }
            }
            strips.AddRange(Clipper.Union(quads, FillRule.NonZero));
        }
        deadline.Check(token);
        var filled = Clipper.Union(strips, FillRule.NonZero);
        // Apply the clearance once in translation space. Positive offset shrinks
        // holes. Retain every surviving ring and its winding.
        return Offset(filled);
    }
    private static Paths64 Offset(Paths64 filled) => Clipper.InflatePaths(filled, 1.003 * Scale, JoinType.Miter, EndType.Polygon);
}
