namespace Nesting;

// Each query expands its bounds by the full clearance. Previously inserted
// shapes cover every cell of their original box. A stamp removes duplicates.
internal sealed class SpatialIndex
{
    private readonly Dictionary<(int, int), List<int>> cells = [];
    private int[] seen;
    private int stamp;
    private readonly double cell;
    public SpatialIndex(Box sheet, int count)
    {
        seen = new int[count];
        cell = Math.Max(128, Math.Max(sheet.Right, sheet.Top) / 64);
    }
    private int Cell(double x) => (int)Math.Floor(x / cell);
    public IEnumerable<int> Nearby(Box b)
    {
        if (stamp == int.MaxValue) { Array.Clear(seen); stamp = 0; }
        int query = ++stamp;
        for (int x = Cell(b.Left - 1); x <= Cell(b.Right + 1); x++)
            for (int y = Cell(b.Bottom - 1); y <= Cell(b.Top + 1); y++)
                if (cells.TryGetValue((x, y), out var entries))
                    foreach (int i in entries)
                        if (seen[i] != query)
                        {
                            seen[i] = query;
                            yield return i;
                        }
    }
    public void Add(Box b, int id)
    {
        if (id >= seen.Length) Array.Resize(ref seen, Math.Max(id + 1, seen.Length * 2));
        for (int x = Cell(b.Left); x <= Cell(b.Right); x++)
            for (int y = Cell(b.Bottom); y <= Cell(b.Top); y++)
            {
                if (!cells.TryGetValue((x, y), out var entries)) cells[(x, y)] = entries = [];
                entries.Add(id);
            }
    }
}
