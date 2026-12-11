using Clipper2Lib;

namespace Nesting;

// Ear clipping runs once per rotation. Recombine adjacent ears whenever their
// union is convex. Pairwise convex Minkowski sums then require only a few unions.
internal static class ConvexParts
{
    private static Int128 Turn(Point64 a, Point64 b, Point64 c) =>
        (Int128)(b.X - a.X) * (c.Y - a.Y) - (Int128)(b.Y - a.Y) * (c.X - a.X);

    internal static Paths64? Split(Path64 input)
    {
        var ring = Clipper.TrimCollinear(input);
        if (ring.Count < 3) return null;
        if (IsConvex(ring)) return new Paths64 { ring };
        var parts = new Paths64();
        while (ring.Count > 3)
        {
            bool clipped = false;
            for (int i = 0; i < ring.Count; i++)
            {
                var a = ring[(i + ring.Count - 1) % ring.Count]; var b = ring[i]; var c = ring[(i + 1) % ring.Count];
                if (Turn(a, b, c) <= 0) continue;
                bool occupied = false;
                foreach (var p in ring)
                {
                    if (p == a || p == b || p == c) continue;
                    if (Turn(a, b, p) >= 0 && Turn(b, c, p) >= 0 && Turn(c, a, p) >= 0) { occupied = true; break; }
                }
                if (occupied) continue;
                parts.Add(new Path64 { a, b, c }); ring.RemoveAt(i); clipped = true; break;
            }
            if (!clipped) return null;
        }
        parts.Add(ring);
        for (int i = 0; i < parts.Count; i++)
            for (int j = i + 1; j < parts.Count; j++)
            {
                var combined = Merge(parts[i], parts[j]);
                if (combined == null) continue;
                parts[i] = combined; parts.RemoveAt(j);
                j = i;
            }
        return parts;
    }

    private static bool IsConvex(Path64 p)
    {
        for (int i = 0; i < p.Count; i++)
            if (Turn(p[i], p[(i + 1) % p.Count], p[(i + 2) % p.Count]) < 0) return false;
        return true;
    }

    private static Path64? Merge(Path64 a, Path64 b)
    {
        for (int i = 0; i < a.Count; i++)
            for (int j = 0; j < b.Count; j++)
            {
                if (a[i] != b[(j + 1) % b.Count] || a[(i + 1) % a.Count] != b[j]) continue;
                var joined = new Path64(a.Count + b.Count - 2);
                for (int k = 1; k <= a.Count; k++) joined.Add(a[(i + k) % a.Count]);
                for (int k = 2; k < b.Count; k++) joined.Add(b[(j + k) % b.Count]);
                return IsConvex(joined) ? joined : null;
            }
        return null;
    }

    // Starting at the bottom-left support vertex makes each CCW edge sequence
    // angularly sorted. Merge the two streams and consume parallel edges together.
    internal static Path64 DifferenceHull(Path64 a, Path64 b)
    {
        int first = 0, second = 0;
        for (int i = 1; i < a.Count; i++)
            if (a[i].Y < a[first].Y || a[i].Y == a[first].Y && a[i].X < a[first].X) first = i;
        // The bottom-left vertex of -B is the top-right vertex of B.
        for (int i = 1; i < b.Count; i++)
            if (b[i].Y > b[second].Y || b[i].Y == b[second].Y && b[i].X > b[second].X) second = i;
        var hull = new Path64(a.Count + b.Count);
        int usedA = 0, usedB = 0;
        while (usedA < a.Count || usedB < b.Count)
        {
            hull.Add(a[first] - b[second]);
            int ai = (first + 1) % a.Count, bi = (second + 1) % b.Count;
            var u = a[ai] - a[first]; var v = b[second] - b[bi];
            Int128 cross = usedA == a.Count ? -1 : usedB == b.Count ? 1 : (Int128)u.X * v.Y - (Int128)u.Y * v.X;
            if (cross >= 0) { first = ai; usedA++; }
            if (cross <= 0) { second = bi; usedB++; }
        }
        return hull;
    }
}
