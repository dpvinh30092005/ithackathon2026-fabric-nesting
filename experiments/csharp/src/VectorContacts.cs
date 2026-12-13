namespace Nesting;

// All coordinates here refer to the original uninflated vectors. A moving
// shape is expressed at lower-left (0,0), so each result is a translation.
internal static class VectorContacts
{
    private const double Gap = 1;

    private static IEnumerable<(Point Surface, Point Normal)> Faces(Point[] ring, int offset)
    {
        int count = Math.Min(8, ring.Length);
        for (int i = 0; i < count; i++)
        {
            int j = (offset + i * ring.Length / count) % ring.Length;
            var a = ring[j]; var b = ring[(j + 1) % ring.Length]; var edge = b - a;
            double length = double.Hypot(edge.X, edge.Y);
            if (length == 0) continue;
            var normal = new Point(edge.Y / length, -edge.X / length);
            yield return (a, normal);
            yield return (new Point(a.X + edge.X / 2, a.Y + edge.Y / 2), normal);
        }
    }

    internal static IEnumerable<Point> Translations(Validator.Shape fixedPart, Validator.Shape moving, int offset)
    {
        if (fixedPart.Radius > 0 && moving.Radius > 0)
        {
            double distance = fixedPart.Radius + moving.Radius + Gap;
            for (int i=0; i<8; i++)
            {
                var (s,c) = Math.SinCos(i * Math.PI / 4);
                yield return fixedPart.Center + new Point(distance*c,distance*s) - moving.Center;
            }
            yield break;
        }
        if (fixedPart.Radius > 0)
        {
            foreach (var (p,n) in Faces(moving.Ring,offset))
                yield return fixedPart.Center - new Point(n.X*(fixedPart.Radius+Gap),n.Y*(fixedPart.Radius+Gap)) - p;
            yield break;
        }
        foreach (var (p,n) in Faces(fixedPart.Ring,offset))
        {
            if (moving.Radius > 0)
                yield return p + new Point(n.X*(moving.Radius+Gap),n.Y*(moving.Radius+Gap)) - moving.Center;
            else
            {
                var support = moving.Ring.MinBy(v=>v.X*n.X + v.Y*n.Y);
                yield return p + n - support;
            }
        }
    }
}
