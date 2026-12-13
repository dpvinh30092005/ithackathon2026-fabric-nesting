using Clipper2Lib;
using System.Diagnostics;

namespace Nesting;

internal sealed class WorkStats
{
    public long CollisionChecks, Candidates, ClipCalls, ClipTicks, CheckTicks, Placed, Trials;
}

internal sealed class Blf(Problem problem, Nfp nfp, Deadline deadline, CancellationToken token, WorkStats stats)
{
    private const long Slab = 128 * Nfp.Scale;
    internal sealed record Item(Rotation Rotation, Point64 Lower, Validator.Shape Shape);
    private sealed class Region(Rect64 rect)
    {
        public Paths64 Paths = [rect.AsPath()];
        public Rect64 Bounds = rect;
        public int Applied;
    }
    private readonly List<Item> items = [];
    private readonly SpatialIndex grid = new(problem.Sheet, 128);
    private readonly Dictionary<(int, long), Region> regions = [];
    private readonly Dictionary<int, long> firstSlab = [];
    private readonly List<Point64> candidates = [];
    private double usedRight;
    public double UsedRight => usedRight;

    private Paths64 RegionAt(Rotation r, long slab, Rect64 rect)
    {
        var key = (r.Id, slab);
        if (!regions.TryGetValue(key, out var region)) regions[key] = region = new Region(rect);
        if (region.Paths.Count == 0) return region.Paths;
        rect = region.Bounds;
        var obstacles = new Paths64();
        for (int i = region.Applied; i < items.Count; i++)
        {
            var item = items[i];
            var b = item.Shape.Bounds;
            if (b.Right + 2 < rect.left / (double)Nfp.Scale || b.Left - 2 > rect.right / (double)Nfp.Scale + r.Width) continue;
            if (b.Top + 2 < rect.top / (double)Nfp.Scale || b.Bottom - 2 > rect.bottom / (double)Nfp.Scale + r.Height) continue;
            var forbidden = nfp.Get(item.Rotation, r, deadline, token);
            foreach (var loop in forbidden) obstacles.Add(Clipper.TranslatePath(loop, item.Lower.X, item.Lower.Y));
        }
        if (obstacles.Count > 0)
        {
            deadline.Check(token);
            long start = Stopwatch.GetTimestamp();
            // RectClip each winding ring before the much more expensive Boolean.
            // Expand by a grid unit so coincident slab edges are unambiguous.
            var window = new Rect64(rect.left - 1, rect.top - 1, rect.right + 1, rect.bottom + 1);
            region.Paths = Clipper.Difference(region.Paths, Clipper.RectClip(window, obstacles), FillRule.NonZero);
            if (region.Paths.Count != 0) region.Bounds = Clipper.GetBounds(region.Paths);
            stats.ClipTicks += Stopwatch.GetTimestamp() - start;
            stats.ClipCalls++;
        }
        region.Applied = items.Count;
        return region.Paths;
    }

    // A zero-width/height inner-fit interval has no polygonal area for Clipper.
    // Intersect the translation line directly with every forbidden ring.
    private void LineContacts(Rotation r, Rect64 rect)
    {
        candidates.Add(new(rect.left, rect.top)); candidates.Add(new(rect.right, rect.bottom));
        bool horizontal = rect.top == rect.bottom;
        foreach (var item in items)
            foreach (var loop in nfp.Get(item.Rotation, r, deadline, token))
            {
                for (int i = 0; i < loop.Count; i++)
                {
                    var a = loop[i] + item.Lower; var b = loop[(i + 1) % loop.Count] + item.Lower;
                    long v = horizontal ? rect.top : rect.left;
                    long av = horizontal ? a.Y : a.X, bv = horizontal ? b.Y : b.X;
                    if (av == bv || v < Math.Min(av, bv) || v > Math.Max(av, bv)) continue;
                    long au = horizontal ? a.X : a.Y, bu = horizontal ? b.X : b.Y;
                    double u = au + (bu - au) * ((v - av) / (double)(bv - av));
                    for (long k = (long)Math.Floor(u); k <= (long)Math.Ceiling(u); k++)
                    {
                        var p = horizontal ? new Point64(k, v) : new Point64(v, k);
                        if (p.X >= rect.left && p.X <= rect.right && p.Y >= rect.top && p.Y <= rect.bottom) candidates.Add(p);
                    }
                }
            }
    }

    public Placement? Place(Rotation[] rotations, int set, bool bestFit, bool useLeft, double tie)
    {
        var best = Find(rotations, bestFit, useLeft, tie);
        if (best == null) return null;
        Add(best);
        stats.Placed++;
        return Pose(best, set);
    }

    internal static Placement Pose(Item item, int set) => item.Rotation.Pose(
        new(item.Lower.X / (double)Nfp.Scale, item.Lower.Y / (double)Nfp.Scale), set);

    // Repeated probes share insertion-only region caches without adding obstacles.
    internal Item? Find(IReadOnlyList<Rotation> rotations, bool bestFit, bool useLeft, double tie, Item? exclude = null)
    {
        Item? best = null;
        double bestScore = double.PositiveInfinity;
        foreach (var r in rotations)
        {
            if (r.Width > problem.Sheet.Right + 1e-9 || r.Height > problem.Sheet.Top + 1e-9) continue;
            long xmax = Math.Max(0, (long)Math.Floor((problem.Sheet.Right - r.Width) * Nfp.Scale));
            long ymax = Math.Max(0, (long)Math.Floor((problem.Sheet.Top - r.Height) * Nfp.Scale));
            double Score(Point64 p)
            {
                double right = p.X / (double)Nfp.Scale + r.Width;
                if (useLeft) return p.X / (double)Nfp.Scale;
                return bestFit ? Math.Max(usedRight, right) + 0.005 * (right + p.Y / (double)Nfp.Scale) : right;
            }
            for (long s = firstSlab.GetValueOrDefault(r.Id); s * Slab <= xmax; s++)
            {
                deadline.Check(token);
                var rect = new Rect64(s * Slab, 0, Math.Min((s + 1) * Slab, xmax), ymax);
                if (Score(new Point64(rect.left, 0)) > bestScore + tie) break;
                candidates.Clear();
                if (rect.left == rect.right || ymax == 0) LineContacts(r, rect);
                else
                {
                    foreach (var loop in RegionAt(r, s, rect)) candidates.AddRange(loop);
                    if (candidates.Count == 0 && s == firstSlab.GetValueOrDefault(r.Id))
                        firstSlab[r.Id] = s + 1;
                }
                candidates.Sort((a, b) =>
                {
                    int cmp = Score(a).CompareTo(Score(b));
                    return cmp != 0 ? cmp : a.Y.CompareTo(b.Y);
                });
                bool found = false;
                foreach (var p in candidates)
                {
                    if (exclude != null && exclude.Rotation.Id == r.Id && exclude.Lower == p) continue;
                    double score = Score(p);
                    if (score > bestScore + tie) break;
                    if (Math.Abs(score - bestScore) <= tie && best != null && p.Y >= best.Lower.Y) continue;
                    var lower = new Point(p.X / (double)Nfp.Scale, p.Y / (double)Nfp.Scale);
                    var shape = r.At(lower);
                    stats.Candidates++;
                    long start = Stopwatch.GetTimestamp();
                    bool clear = problem.Sheet.Contains(shape.Bounds, 1e-9);
                    foreach (int j in grid.Nearby(shape.Bounds))
                    {
                        stats.CollisionChecks++;
                        if (Validator.TooClose(shape, items[j].Shape, deadline, token)) { clear = false; break; }
                    }
                    stats.CheckTicks += Stopwatch.GetTimestamp() - start;
                    if (!clear) continue;
                    best = new Item(r, p, shape); bestScore = score; found = true; break;
                }
                if (found && !bestFit) break;
            }
        }
        return best;
    }

    internal static Item FromPose(Rotation r, Placement pose)
    {
        var lower = pose.Anchor + new Point(r.Bounds.Left, r.Bounds.Bottom);
        return new(r, new(Nfp.Grid(lower.X), Nfp.Grid(lower.Y)), r.At(lower));
    }

    internal bool Fits(Item item)
    {
        deadline.Check(token);
        return problem.Sheet.Contains(item.Shape.Bounds, 1e-9) &&
            !grid.Nearby(item.Shape.Bounds).Any(i => Validator.TooClose(item.Shape, items[i].Shape, deadline, token));
    }

    internal IEnumerable<int> Blockers(Item candidate)
    {
        foreach (int i in grid.Nearby(candidate.Shape.Bounds))
        {
            stats.CollisionChecks++;
            if (Validator.TooClose(candidate.Shape, items[i].Shape, deadline, token)) yield return i;
        }
    }

    internal void Add(Item item)
    {
        grid.Add(item.Shape.Bounds, items.Count);
        items.Add(item);
        usedRight = Math.Max(usedRight, item.Shape.Bounds.Right);
    }
}
