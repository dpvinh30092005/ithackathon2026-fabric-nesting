namespace Nesting;

// Stable slot id = set offset + type offset + occurrence within that set.
internal sealed class RepairSpace
{
    public readonly Problem Problem;
    public readonly Nfp Cache;
    public readonly int[] SlotTypes, Offsets;
    private readonly IReadOnlyList<Rotation>[] banks;
    private readonly Lazy<Rotation[]>[] refined;
    public IReadOnlyList<Rotation> Bank(int type) => banks[type];

    public RepairSpace(Problem problem, Construction construction)
    {
        Problem = problem;
        Cache = construction.Cache;
        banks = Enumerable.Range(0, problem.Types.Length).Select(construction.Rotations).ToArray();
        int baseId = banks.SelectMany(bank => bank).Max(r => r.Id) + 1;
        refined = Enumerable.Range(0,banks.Length).Select(t => new Lazy<Rotation[]>(() =>
        {
            if (problem.Types[t].IsCircle) return [];
            // Use the smallest bounding-box orientation as the local reference.
            var primary = banks[t].MinBy(r => r.Width*r.Height)!;
            double[] offsets = [-7.5, -2.5, 2.5, 7.5];
            return offsets.Select((angle,i) => new Rotation(problem.Types[t], t,
                primary.Angle + angle*Math.PI/180, baseId+4*t+i)).ToArray();
        })).ToArray();
        SlotTypes = Enumerable.Range(0, banks.Length).SelectMany(t => Enumerable.Repeat(t, problem.Types[t].Quantity)).ToArray();
        Offsets = Enumerable.Range(0, banks.Length).Select(t => Array.IndexOf(SlotTypes, t)).ToArray();
    }
    public IReadOnlyList<Rotation> Refined(int type) => refined[type].Value;
    public Rotation Resolve(Placement p) => banks[p.Type].FirstOrDefault(r => r.Angle == p.Angle)
        ?? Refined(p.Type).First(r => r.Angle == p.Angle);
}

internal sealed class SearchState
{
    private readonly RepairSpace space;
    private readonly Deadline deadline;
    private readonly CancellationToken token;
    private readonly WorkStats stats;
    private Placement?[] poses;
    private Blf? blf;
    private List<int>? indexedIds;
    private int[] missing;
    public int Capacity => poses.Length;
    public int TypeOf(int id) => space.SlotTypes[id % space.SlotTypes.Length];
    private int SetOf(int id) => 1 + id / space.SlotTypes.Length;
    public Placement? this[int id] => poses[id];
    public int Missing(int type) => missing[type];
    public double MissingArea => Enumerable.Range(0, missing.Length).Sum(t => missing[t] * space.Problem.Types[t].Area);
    public IEnumerable<int> Slots => Enumerable.Range(0, Capacity);
    public IEnumerable<Placement> Placed => poses.OfType<Placement>();

    public SearchState(RepairSpace space, Incumbent incumbent, Deadline deadline, CancellationToken token, WorkStats stats)
    {
        this.space = space; this.deadline = deadline; this.token = token; this.stats = stats;
        int target = checked(incumbent.Count + 1);
        poses = new Placement?[checked(target * space.SlotTypes.Length)];
        missing = space.Problem.Types.Select(p => checked(target * p.Quantity)).ToArray();
        foreach (var p in incumbent.Poses)
        {
            int id = (p.SetId - 1) * space.SlotTypes.Length + space.Offsets[p.Type];
            while (poses[id].HasValue) id++;
            if (SetOf(id) != p.SetId || TypeOf(id) != p.Type) throw new InvalidDataException("Incumbent quantities disagree.");
            poses[id] = p; missing[p.Type]--;
        }
    }

    public SearchState Clone()
    {
        var copy = (SearchState)MemberwiseClone();
        copy.poses = (Placement?[])poses.Clone();
        copy.missing = (int[])missing.Clone();
        copy.blf = null;
        copy.indexedIds = null;
        return copy;
    }

    private Rotation RotationOf(Placement p) => space.Resolve(p);
    public Box Bounds(int id)
    {
        var p = poses[id]!.Value; var b = RotationOf(p).Bounds;
        return new(b.Left + p.Anchor.X, b.Bottom + p.Anchor.Y, b.Right + p.Anchor.X, b.Top + p.Anchor.Y);
    }

    private Blf Index()
    {
        if (blf != null) return blf;
        var rebuilt = new Blf(space.Problem, space.Cache, deadline, token, stats);
        var ids = new List<int>();
        foreach (int id in Slots)
        {
            if (poses[id] is not Placement p) continue;
            deadline.Check(token);
            rebuilt.Add(Blf.FromPose(RotationOf(p), p));
            ids.Add(id);
        }
        indexedIds = ids;
        return blf = rebuilt;
    }

    public Placement Remove(int id)
    {
        var p = poses[id] ?? throw new InvalidOperationException("Slot is empty.");
        poses[id] = null; missing[p.Type]++;
        blf = null; // Discard grid, free regions and first-slab cursors together.
        return p;
    }

    public Blf.Item? Probe(int id, bool bestFit, Blf.Item? exclude = null, bool refined = false) =>
        poses[id] == null ? Index().Find(refined ? space.Refined(TypeOf(id)) : space.Bank(TypeOf(id)), bestFit, false, 1e-7, exclude) : null;

    public bool Insert(int id, Blf.Item choice)
    {
        var b = choice.Shape.Bounds;
        return Store(id, choice.Rotation.Pose(new(b.Left,b.Bottom),SetOf(id)), choice);
    }

    public Blf.Item? Contact(int id, Random random)
    {
        if (poses[id].HasValue) return null;
        var occupied = Slots.Where(i=>poses[i].HasValue).ToArray();
        if (occupied.Length == 0) return null;
        var bank = space.Bank(TypeOf(id));
        int position = random.Next(occupied.Length), angle = random.Next(bank.Count);
        for (int i=0; i<Math.Min(12,occupied.Length); i++)
        {
            deadline.Check(token);
            var pose = poses[occupied[(position+i*occupied.Length/Math.Min(12,occupied.Length))%occupied.Length]]!.Value;
            var obstacle = Blf.FromPose(RotationOf(pose),pose).Shape;
            for (int j=0; j<Math.Min(4,bank.Count); j++)
            {
                var r=bank[(angle+j)%bank.Count];
                foreach (var lower in VectorContacts.Translations(obstacle,r.At(default),random.Next(10000)))
                {
                    if (!space.Problem.Sheet.Contains(new(lower.X,lower.Y,lower.X+r.Width,lower.Y+r.Height),1e-9)) continue;
                    var item=Blf.FromPose(r,r.Pose(lower,SetOf(id)));
                    if (Index().Fits(item)) return item;
                }
            }
        }
        return null;
    }

    private bool Store(int id, Placement pose, Blf.Item item)
    {
        if (poses[id].HasValue || TypeOf(id) != pose.Type || SetOf(id) != pose.SetId || !Index().Fits(item)) return false;
        blf!.Add(item); indexedIds!.Add(id); poses[id] = pose; missing[pose.Type]--;
        return true;
    }

    public bool Restore(int id, Placement pose) => Store(id, pose, Blf.FromPose(RotationOf(pose), pose));
    public int[] Blockers(Blf.Item item) => Index().Blockers(item).Select(i => indexedIds![i]).ToArray();
    public bool Move(int id, Placement destination)
    {
        var original = Remove(id);
        try { return Restore(id, destination); }
        finally
        {
            if (!poses[id].HasValue) { poses[id] = original; missing[original.Type]--; blf = null; }
        }
    }
}
