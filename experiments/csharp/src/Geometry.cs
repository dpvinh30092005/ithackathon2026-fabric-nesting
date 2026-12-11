using System.Numerics;

namespace Nesting;

internal readonly record struct Point(double X, double Y)
{
    public static Point operator +(Point a, Point b) => new(a.X + b.X, a.Y + b.Y);
    public static Point operator -(Point a, Point b) => new(a.X - b.X, a.Y - b.Y);
    public Point Rotate(double sin, double cos) => new(X * cos - Y * sin, X * sin + Y * cos);
}

internal readonly record struct Box(double Left, double Bottom, double Right, double Top)
{
    public static Box Circle(Point p, double r) => new(p.X - r, p.Y - r, p.X + r, p.Y + r);
    public static Box Of(ReadOnlySpan<Point> points)
    {
        var p = points[0];
        double l = p.X, r = p.X, b = p.Y, t = p.Y;
        foreach (var v in points)
        {
            l = Math.Min(l, v.X); r = Math.Max(r, v.X);
            b = Math.Min(b, v.Y); t = Math.Max(t, v.Y);
        }
        return new(l, b, r, t);
    }
    public bool Contains(Box other, double tolerance = 0) =>
        other.Left >= Left - tolerance && other.Right <= Right + tolerance &&
        other.Bottom >= Bottom - tolerance && other.Top <= Top + tolerance;
}

internal static class Geometry
{
    // Every finite binary64 is an integer multiple of 2^-1074.
    private static BigInteger Units(double value)
    {
        var bits = BitConverter.DoubleToUInt64Bits(value);
        int exponent = (int)((bits >> 52) & 2047);
        ulong fraction = bits & ((1UL << 52) - 1);
        if (exponent != 0) fraction |= 1UL << 52;
        var units = new BigInteger(fraction) << Math.Max(0, exponent - 1);
        return value < 0 ? -units : units;
    }

    public static double PolygonArea(ReadOnlySpan<Point> ring)
    {
        var x0 = Units(ring[0].X); var y0 = Units(ring[0].Y);
        BigInteger px = 0, py = 0, sum = 0;
        foreach (var p in ring)
        {
            var x = Units(p.X) - x0; var y = Units(p.Y) - y0;
            sum += px * y - py * x;
            px = x; py = y;
        }
        if (sum.Sign <= 0) throw new InvalidDataException("Expected a positive-area CCW polygon.");
        int shift = Math.Max(0, (int)sum.GetBitLength() - 53);
        // Truncating the exact translated shoelace sum gives a conservative area.
        return Math.ScaleB((double)(sum >> shift), shift - 2149);
    }

    public static int Orient(Point a, Point b, Point c)
    {
        var ab = b - a; var ac = c - a;
        double p = ab.X * ac.Y, q = ab.Y * ac.X, det = p - q;
        if (Math.Abs(det) > 1e-15 * (Math.Abs(p) + Math.Abs(q)) && Math.Abs(det) > 1e-300)
            return Math.Sign(det);
        return ((Units(b.X) - Units(a.X)) * (Units(c.Y) - Units(a.Y))
              - (Units(b.Y) - Units(a.Y)) * (Units(c.X) - Units(a.X))).Sign;
    }

    public static bool OnSegment(Point a, Point b, Point p) =>
        p.X >= Math.Min(a.X, b.X) && p.X <= Math.Max(a.X, b.X) &&
        p.Y >= Math.Min(a.Y, b.Y) && p.Y <= Math.Max(a.Y, b.Y) && Orient(a, b, p) == 0;

    public static bool Intersects(Point a, Point b, Point c, Point d)
    {
        if (Math.Max(a.X, b.X) < Math.Min(c.X, d.X) || Math.Max(c.X, d.X) < Math.Min(a.X, b.X) ||
            Math.Max(a.Y, b.Y) < Math.Min(c.Y, d.Y) || Math.Max(c.Y, d.Y) < Math.Min(a.Y, b.Y)) return false;
        int i = Orient(a, b, c), j = Orient(a, b, d), k = Orient(c, d, a), l = Orient(c, d, b);
        return i * j < 0 && k * l < 0 || i == 0 && OnSegment(a, b, c) || j == 0 && OnSegment(a, b, d) ||
            k == 0 && OnSegment(c, d, a) || l == 0 && OnSegment(c, d, b);
    }

    public static void CheckSimple(Point[] ring)
    {
        int n = ring.Length;
        for (int i = 0; i < n; i++)
        {
            Point a = ring[i], b = ring[(i + 1) % n], c = ring[(i + 2) % n];
            if (a == b || OnSegment(a, b, c) || OnSegment(b, c, a))
                throw new InvalidDataException("Repeated vertex or overlapping adjacent edges.");
            for (int j = i + 2; j < n; j++)
                if (!(i == 0 && j == n - 1) && Intersects(a, b, ring[j], ring[(j + 1) % n]))
                    throw new InvalidDataException("Self-intersecting polygon.");
        }
    }
}
