using System.Diagnostics;
using System.Globalization;

namespace Nesting;

internal sealed class Construction
{
    private readonly Problem problem;
    private readonly Output output;
    private Deadline deadline;
    private readonly CancellationToken token;
    private readonly Stopwatch watch;
    private readonly Rotation[][] rotations;
    private readonly Rotation[][] aligned;
    private readonly int[] variantBest = new int[10];
    private readonly double[] perimeters;
    private readonly double[] longSides;
    private readonly Nfp cache = new();
    internal Nfp Cache => cache;
    internal IReadOnlyList<Rotation> Rotations(int type) => Array.AsReadOnly(rotations[type]);
    public double TimeBest => timeBest;
    private readonly object publication = new();
    private readonly WorkStats[] work;
    private readonly int seed;
    private double timeBest, publishSeconds, bestLength = double.PositiveInfinity;
    private int rejected;
    public double PreprocessSeconds { get; }
    public int SafeCount { get; private set; }

    internal Construction(Problem problem, Output output, Deadline search, Stopwatch watch, int threads = 2, int seed = 1, CancellationToken token = default)
    {
        this.problem = problem; this.output = output; deadline = search; this.watch = watch; this.token = token; this.seed = seed;
        work = Enumerable.Range(0, threads).Select(_ => new WorkStats()).ToArray();
        var bank = new List<Rotation[]>();
        aligned = new Rotation[problem.Types.Length][];
        perimeters = new double[problem.Types.Length];
        longSides = new double[problem.Types.Length];
        int id = 0;
        for (int t = 0; t < problem.Types.Length; t++)
        {
            var p = problem.Types[t];
            var angles = new List<double> { 0 };
            double mbr = 0;
            if (!p.IsCircle)
            {
                angles.AddRange([Math.PI, Math.PI / 2, 3 * Math.PI / 2]);
                double longest = 0, primary = 0, minArea = double.PositiveInfinity;
                for (int i = 0; i < p.Local.Length; i++)
                {
                    var v = p.Local[(i + 1) % p.Local.Length] - p.Local[i];
                    double len = double.Hypot(v.X, v.Y), angle = -Math.Atan2(v.Y, v.X);
                    perimeters[t] += len;
                    if (len > longest) { longest = len; primary = angle; }
                    var b = Box.Of(p.Place(default, angle));
                    double area = (b.Right - b.Left) * (b.Top - b.Bottom);
                    if (area < minArea) { minArea = area; mbr = angle; }
                }
                foreach (double a in new[] { primary, mbr })
                    for (int k = 0; k < 4; k++)
                    {
                        double angle = (a + k * Math.PI / 2 + Math.Tau) % Math.Tau;
                        if (!angles.Any(b => Math.Abs(Math.IEEERemainder(b - angle, Math.Tau)) < 1e-9)) angles.Add(angle);
                    }
            }
            else perimeters[t] = Math.Tau * p.Radius;
            var variants = angles.Select(a => new Rotation(p, t, a, id++)).ToArray();
            Rotation.LinkQuarterTurns(variants);
            aligned[t] = variants.Where(r => Math.Abs(Math.IEEERemainder(r.Angle - mbr, Math.PI / 2)) < 1e-9).ToArray();
            longSides[t] = Math.Max(aligned[t][0].Width, aligned[t][0].Height);
            bank.Add(variants);
        }
        rotations = bank.ToArray(); PreprocessSeconds = watch.Elapsed.TotalSeconds;
    }

    private void Publish(List<Placement> poses, int n, double length)
    {
        lock (publication)
        {
            if (n == 0 || n < output.Count || n == output.Count && length >= bestLength) return;
            long start = Stopwatch.GetTimestamp();
            try
            {
                if (output.TryPublish(poses, token, length))
                {
                    bestLength = length; timeBest = watch.Elapsed.TotalSeconds;
                }
            }
            catch (InvalidDataException) { rejected++; }
            finally { publishSeconds += Stopwatch.GetElapsedTime(start).TotalSeconds; }
        }
    }

    private int[] Order(int variant) => Enumerable.Range(0, rotations.Length).OrderByDescending(t => variant switch
    {
        1 or 8 => perimeters[t],
        2 => rotations[t][0].Width * rotations[t][0].Height,
        3 => perimeters[t] * perimeters[t] / problem.Types[t].Area,
        6 => longSides[t],
        _ => problem.Types[t].Area
    }).ToArray();

    private void Safe()
    {
        // Guillotine free rectangles reserve the gap only between neighbours.
        // Padding the outer container cancels the padding on its far edges.
        const double gap = 1;
        var free = new List<Box> { new(0, 0, problem.Sheet.Right + gap, problem.Sheet.Top + gap) };
        var order = Order(0); var poses = new List<Placement>();
        int sets = 0, complete = 0; double length = 0, completeLength = 0;
        while (problem.UpperBound == null || sets < problem.UpperBound)
        {
            foreach (int type in order)
                for (int copy = 0; copy < problem.Types[type].Quantity; copy++)
                {
                    deadline.Check(token);
                    Rotation? chosen = null; int slot = -1; double score = double.PositiveInfinity;
                    for (int i = 0; i < free.Count; i++)
                    {
                        var b = free[i];
                        foreach (var r in rotations[type])
                        {
                            double dw = b.Right - b.Left - r.Width - gap, dh = b.Top - b.Bottom - r.Height - gap;
                            if (dw < -1e-9 || dh < -1e-9) continue;
                            double cost = Math.Min(dw, dh) + 0.001 * Math.Max(dw, dh);
                            if (cost < score) { score = cost; chosen = r; slot = i; }
                        }
                    }
                    if (chosen == null) goto done;
                    var f = free[slot]; free.RemoveAt(slot);
                    double x = f.Left + chosen.Width + gap, y = f.Bottom + chosen.Height + gap;
                    bool vertical = f.Right - x > f.Top - y;
                    if (x < f.Right) free.Add(new(x, f.Bottom, f.Right, vertical ? f.Top : y));
                    if (y < f.Top) free.Add(new(f.Left, y, vertical ? x : f.Right, f.Top));
                    poses.Add(chosen.Pose(new(f.Left, f.Bottom), sets + 1));
                    length = Math.Max(length, x - gap);
                }
            sets++; complete = poses.Count; completeLength = length;
            if ((sets & (sets - 1)) == 0) Publish(poses, sets, length);
            if (watch.Elapsed.TotalSeconds - PreprocessSeconds > 0.6) break;
        }
    done:
        if (poses.Count > complete) poses.RemoveRange(complete, poses.Count - complete);
        Publish(poses, sets, completeLength); SafeCount = output.Count;
    }

    private int Trial(int variant, int target, WorkStats stats)
    {
        stats.Trials++;
        var blf = new Blf(problem, cache, deadline, token, stats);
        var order = Order(variant);
        var placed = new List<Placement>[order.Length];
        var banks = new Rotation[order.Length][];
        foreach (int t in order)
        {
            placed[t] = [];
            var all = rotations[t];
            banks[t] = variant switch
            {
                0 or 2 or 6 or 7 or 8 => all.Take(4).ToArray(),
                1 or 5 => aligned[t],
                4 => all.Take(2).ToArray(),
                3 => all.Skip(4).DefaultIfEmpty(all[0]).ToArray(),
                _ => all
            };
        }
        int block = variant == 2 ? 4 : target;
        int n = 0;
        // After the joint target fits, try inserting another full set into
        // residual pockets before paying to reconstruct at a larger target.
        for (int goal = Math.Min(block, target); ; goal = goal < target ? Math.Min(goal + block, target) : goal + 1)
        {
            foreach (int t in order)
            {
                int q = problem.Types[t].Quantity;
                int end = checked(q * goal);
                while (placed[t].Count < end)
                {
                    var pose = blf.Place(banks[t], placed[t].Count / q + 1, variant is 1 or 3 or 8, variant == 7, variant == 0 ? 0 : 1e-7);
                    if (pose == null) break;
                    placed[t].Add(pose.Value);
                }
            }
            n = order.Min(t => placed[t].Count / problem.Types[t].Quantity);
            variantBest[variant] = Math.Max(n, variantBest[variant]);
            if (n > 0 && n >= output.Count)
            {
                var list = new List<Placement>(); double length = 0;
                foreach (int t in order)
                    foreach (var p in placed[t].Take(n * problem.Types[t].Quantity))
                    {
                        list.Add(p);
                        var r = banks[t].First(r => r.Angle == p.Angle);
                        length = Math.Max(length, p.Anchor.X + r.Bounds.Right);
                    }
                Publish(list, n, length);
            }
            if (n < goal || n == problem.UpperBound || n >= target + 4 || goal >= int.MaxValue / 40) break;
        }
        if (n >= target)
            return (int)Math.Min(int.MaxValue / 40, Math.Max(n + 1.0, n * problem.Sheet.Right / blf.UsedRight));
        double packedArea = order.Sum(t => placed[t].Count * problem.Types[t].Area);
        return Math.Min(target - 1, (int)(packedArea / problem.SetArea));
    }

    internal void Repeat(Deadline end)
    {
        deadline = end;
        for (int pass = 1; end.Remaining > TimeSpan.FromMilliseconds(300) && output.Count != problem.UpperBound && !token.IsCancellationRequested; pass++)
            Run(pass: pass);
    }

    public void Run(bool safeOnly = false, int pass = 0)
    {
        try
        {
            if (pass == 0) Safe();
            if (safeOnly || output.Count == problem.UpperBound) return;
            int next = -1;
            int[] schedule = [0, 6, 5, 8, 4, 7, 2, 9, 1, 3];
            Parallel.For(0, work.Length, new ParallelOptions { MaxDegreeOfParallelism = work.Length }, worker =>
            {
                try
                {
                    for (int job = Interlocked.Increment(ref next); job < schedule.Length; job = Interlocked.Increment(ref next))
                    {
                        deadline.Check(token);
                        if (output.Count == problem.UpperBound) break;
                        int variant = schedule[(job + pass + (int)((uint)(seed - 1) % (uint)schedule.Length)) % schedule.Length];
                        double nominal = problem.Sheet.Right * problem.Sheet.Top / problem.SetArea;
                        // The target grows from an achieved result even on tiny-piece inputs.
                        double fraction = pass == 0 ? 0.77 : 0.70 + 0.025 * (pass % 8);
                        int target = (int)Math.Clamp(Math.Min(Math.Round(nominal * fraction), Math.Max(32.0, 2.0 * output.Count)), 1, int.MaxValue / 40 - 1);
                        target = Math.Max(target, output.Count + 1);
                        if (output.Count == 0) target = 1;
                        var tried = new HashSet<int>();
                        for (int attempt = 0; attempt < 4 && tried.Add(target); attempt++)
                        {
                            int suggestion = Trial(variant, target, work[worker]);
                            if (output.Count == problem.UpperBound) break;
                            int floor = output.Count + 1;
                            target = (int)Math.Min(problem.UpperBound ?? int.MaxValue / 40,
                                Math.Clamp(suggestion, floor, int.MaxValue / 40));
                            if (tried.Contains(target) && !tried.Contains(floor)) target = floor;
                        }
                    }
                }
                catch (OperationCanceledException) { }
            });
        }
        catch (OperationCanceledException) { }
    }

    public string Metrics()
    {
        var elapsed = watch.Elapsed.TotalSeconds;
        return string.Create(CultureInfo.InvariantCulture,
            $"n={output.Count} safe_n={SafeCount} time_best_s={timeBest:F6} preprocess_s={PreprocessSeconds:F6} placement_s={elapsed - PreprocessSeconds - publishSeconds:F6} publish_s={publishSeconds:F6} nfp_requests={cache.Requests} nfp_builds={cache.Builds} symmetry_reuses={cache.Symmetries} nfp_worker_s={cache.BuildSeconds:F6} clip_worker_s={work.Sum(w => w.ClipTicks) / (double)Stopwatch.Frequency:F6} collision_worker_s={work.Sum(w => w.CheckTicks) / (double)Stopwatch.Frequency:F6} collision_checks={work.Sum(w => w.CollisionChecks)} candidates={work.Sum(w => w.Candidates)} placed={work.Sum(w => w.Placed)} trials={work.Sum(w => w.Trials)} variant_sets={string.Join(',', variantBest)} rejected={rejected}");
    }
}
