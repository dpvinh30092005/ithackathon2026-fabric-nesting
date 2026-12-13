using System.Diagnostics;
using System.Globalization;

namespace Nesting;

internal sealed class Alns(RepairSpace space, Output output, Deadline end, Stopwatch watch, int threads, int seed, CancellationToken token)
{
    private sealed class Worker(int arms)
    {
        public readonly WorkStats Geometry = new();
        public readonly int[] Attempts = new int[arms], Completed = new int[arms], Gains = new int[arms];
        public readonly double[] Seconds = new double[arms];
        public readonly double[] Weights = Enumerable.Repeat(1.0,arms).ToArray();
        public int Improved, FailedTypes;
        public int Restarts, RefineProbes, RefineFits;
        public int Ejections, DirectInsertions, MissedContacts;
        public int ContactProbes, ContactFits;
        public double SmallestDeficit = double.PositiveInfinity;
    }

    private Worker[] workers = [];
    private FailureStats[] failures = [];
    private double? firstGain;
    private double timeBest;
    private int startCount;
    private long cacheRequests, cacheMisses;
    private readonly object gate = new();
    // Optional single-worker fixture observer, after repair and before acceptance.
    internal Action<int,int[],RetainedState,RetainedState>? Trace { get; init; }

    internal static int[] Destroy(SearchState state, int op, double fraction, Random random)
    {
        var occupied = state.Slots.Where(i => state[i].HasValue).ToArray();
        if (occupied.Length == 0) return [];
        var center = state.Bounds(occupied[random.Next(occupied.Length)]);
        double Rank(int id)
        {
            if (op == 0) return random.NextDouble();
            var box = state.Bounds(id);
            if (op == 1) return -box.Right;
            return double.Hypot(box.Left + box.Right - center.Left - center.Right,
                box.Bottom + box.Top - center.Bottom - center.Top);
        }
        return occupied.OrderBy(Rank).Take(Math.Max(1, (int)Math.Round(fraction * occupied.Length))).ToArray();
    }

    private Blf.Item? First(SearchState state, int id, bool bestFit, Worker worker, bool refine)
    {
        var choice = state.Probe(id,bestFit);
        if (choice != null || !refine || space.Problem.Types[state.TypeOf(id)].IsCircle) return choice;
        worker.RefineProbes++;
        choice = state.Probe(id,bestFit,refined:true);
        if (choice != null) worker.RefineFits++;
        return choice;
    }

    private int? Repair(SearchState state, bool bestFit, Worker worker, Random random, bool refine, bool fidelity, FailureStats? stats)
    {
        int? failedSlot = null;
        var order = Enumerable.Range(0, space.Problem.Types.Length)
            .OrderByDescending(t => space.Problem.Types[t].Area * (0.75 + 0.5 * random.NextDouble()));
        foreach (int type in order)
        {
            if (state.Missing(type) == 0) continue;
            foreach (int id in state.Slots.Where(i => state.TypeOf(i) == type && !state[i].HasValue))
            {
                end.Check(token);
                var choice = First(state,id,bestFit,worker,refine);
                if (choice==null && fidelity && state.MissingArea <= 1.5 * space.Problem.SetArea)
                {
                    worker.ContactProbes++;
                    choice=state.Contact(id,random);
                    if (choice!=null) worker.ContactFits++;
                }
                if (choice == null) { failedSlot ??= id; worker.FailedTypes++; break; }
                if (!state.Insert(id, choice)) throw new InvalidOperationException("Fresh repair candidate failed insertion.");
                if (stats != null) stats.Inserts++;
            }
        }
        return failedSlot;
    }

    private void Regret(SearchState state, Worker worker, Random random, bool refine)
    {
        // Insertion alone cannot reopen a blocked type. Compare two distinct
        // feasible contacts for up to three available types at each insertion.
        var types = Enumerable.Range(0,space.Problem.Types.Length)
            .OrderByDescending(t=>space.Problem.Types[t].Area*(0.75+0.5*random.NextDouble())).ToArray();
        var blocked = new HashSet<int>();
        while (true)
        {
            int chosen = -1, considered = 0;
            Blf.Item? item = null;
            double largest = double.NegativeInfinity;
            foreach (int type in types)
            {
                if (blocked.Contains(type) || state.Missing(type)==0) continue;
                int id = state.Slots.First(i=>state.TypeOf(i)==type && !state[i].HasValue);
                var first = First(state,id,false,worker,refine);
                if (first==null) { blocked.Add(type); worker.FailedTypes++; continue; }
                bool extra = !space.Bank(type).Contains(first.Rotation);
                var second = state.Probe(id,false,first,extra);
                double regret = second==null ? space.Problem.Sheet.Right+1 : second.Shape.Bounds.Right-first.Shape.Bounds.Right;
                if (regret>largest) { largest=regret; chosen=id; item=first; }
                if (++considered==3) break;
            }
            if (item==null) return;
            if (!state.Insert(chosen,item)) throw new InvalidOperationException("Regret insertion lost its candidate.");
        }
    }

    private static int SelectArm(Worker worker, Random random, int stale)
    {
        // Weighted reservoir sampling with a persistent exploration floor.
        double total=0;
        int selected=0;
        for (int i=0; i<worker.Weights.Length; i++)
        {
            double weight=worker.Weights[i] * (stale>=6 && i/9==2 ? 2 : 1);
            total+=weight;
            if (random.NextDouble()*total<weight) selected=i;
        }
        return selected;
    }

    // Sample a pose for a missing piece first, then destroy its actual blockers.
    // This can connect small pockets that random destruction leaves untouched.
    private void Eject(SearchState state, Worker worker, Random random)
    {
        var occupied = state.Slots.Where(i => state[i].HasValue).ToArray();
        if (occupied.Length == 0) return;
        int slot = state.Slots.Where(i => !state[i].HasValue)
            .MaxBy(i => space.Problem.Types[state.TypeOf(i)].Area * (0.25 + random.NextDouble()));
        var rotations = space.Bank(state.TypeOf(slot));
        double best = double.PositiveInfinity;
        Blf.Item? choice = null;
        int[] victims = [];
        for (int sample = 0; sample < 64; sample++)
        {
            end.Check(token);
            var r = rotations[random.Next(rotations.Count)];
            double xmax = space.Problem.Sheet.Right - r.Width, ymax = space.Problem.Sheet.Top - r.Height;
            if (xmax < 0 || ymax < 0) continue;
            var b = state.Bounds(occupied[random.Next(occupied.Length)]);
            double x = (sample % 4) switch { 0 => b.Right + 1.003, 1 => b.Left-r.Width-1.003,
                2 => xmax, _ => b.Left };
            double y = random.Next(5) switch { 0 => 0, 1 => ymax, 2 => b.Top + 1.003,
                3 => b.Bottom-r.Height-1.003, _ => b.Bottom };
            var p = new Point(Math.Clamp(x,0,xmax), Math.Clamp(y,0,ymax));
            var item = Blf.FromPose(r,r.Pose(p,1));
            var blocked = state.Blockers(item);
            double cost = blocked.Sum(i => space.Problem.Types[state.TypeOf(i)].Area);
            if (cost >= best || blocked.Length > Math.Max(2,occupied.Length/5)) continue;
            choice = item; best = cost; victims = blocked;
            if (blocked.Length == 0) break;
        }
        if (choice == null) return;
        if (victims.Length == 0 && state.Probe(slot,false) == null) worker.MissedContacts++;
        foreach (int id in victims) state.Remove(id);
        // Keep the sampled vector anchor including sub-grid coordinates.
        var pose = choice.Rotation.Pose(new(choice.Shape.Bounds.Left,choice.Shape.Bounds.Bottom),
            1 + slot / space.SlotTypes.Length);
        if (state.Restore(slot,pose))
        {
            worker.Ejections++;
            if (victims.Length==0) worker.DirectInsertions++;
        }
    }

    internal int[] ChooseDestroy(SearchState state, int arm, int repairKinds, Random random,
        FailureMode mode, int? slot, int w, int step, FailureStats? stats, out bool replaced)
    {
        replaced = false;
        double fraction = (arm / (3*repairKinds)) switch { 0 => 0.05, 1 => 0.10, _ => 0.20 };
        if (mode != FailureMode.Off && slot is int id && !state[id].HasValue)
        {
            stats!.Eligible++;
            if (arm % 3 == 2 && arm / 3 % repairKinds == 1)
            {
                stats.Attempts++;
                long start = Stopwatch.GetTimestamp();
                int cap = Math.Max(1, (int)Math.Round(fraction * state.Slots.Count(i => state[i].HasValue)));
                var actions = FailureDestroy.Generate(state, space, id, cap,
                    FailureDestroy.Proposals(seed, w, step), end, token, stats);
                stats.GenerationTicks += Stopwatch.GetTimestamp() - start;
                start = Stopwatch.GetTimestamp();
                var victims = FailureDestroy.Select(actions, mode == FailureMode.Uniform
                    ? FailureDestroy.Selection(seed, w, step) : null);
                stats.SelectionTicks += Stopwatch.GetTimestamp() - start;
                end.Check(token);
                if (victims.Length != 0)
                {
                    replaced = true;
                    stats.Replacements++;
                    stats.Victims += victims.Length;
                    stats.RemovedArea += victims.Sum(i => space.Problem.Types[state.TypeOf(i)].Area);
                    return victims;
                }
                stats.Fallbacks++;
            }
        }
        return Destroy(state, arm % 3, fraction, random);
    }

    public void Run(bool restartOnly = false, bool ejection = false, bool adaptive = false, bool fidelity = false,
        bool mixed = false, FailureMode failureMode = FailureMode.Off)
    {
        if (failureMode != FailureMode.Off && (restartOnly || ejection || adaptive || fidelity || mixed))
            throw new ArgumentException("Failure selection requires basic LNS.");
        failures = failureMode == FailureMode.Off ? [] : Enumerable.Range(0,threads).Select(_=>new FailureStats()).ToArray();
        firstGain = null;
        timeBest = 0;
        workers = Enumerable.Range(0,threads).Select(_=>new Worker(adaptive?27:18)).ToArray();
        startCount = output.Count;
        cacheRequests = space.Cache.Requests;
        cacheMisses = space.Cache.Builds;
        Parallel.For(0, workers.Length, new ParallelOptions { MaxDegreeOfParallelism = workers.Length }, w =>
        {
            var worker = workers[w];
            var random = new Random(unchecked(seed + 1009 * w));
            var stats = failureMode == FailureMode.Off ? null : failures[w];
            RetainedState best = default, current = default;
            int count = -1, stale = 0;
            for (int step = 0; !token.IsCancellationRequested && end.Remaining.TotalSeconds > 0.4; step++)
            {
                var incumbent = output.Best;
                if (incumbent.Count == space.Problem.UpperBound) break;
                bool fresh = incumbent.Count != count;
                if (fresh)
                {
                    count = incumbent.Count;
                    best = new(new SearchState(space, incumbent, end, token, worker.Geometry));
                    current = best; stale = 0;
                }
                var state = restartOnly ? new SearchState(space, incumbent, end, token, worker.Geometry) : current.State.Clone();
                bool learn = adaptive && (!mixed || (threads == 1 ? step % 2 : w % 2) == 1);
                int baseArm = (step + w * 7) % 18;
                // In a mixed run record both workers in the same 27-column
                // table. The fixed worker never draws a regret-2 arm.
                int arm = learn ? SelectArm(worker,random,stale)
                    : adaptive ? baseArm / 6 * 9 + baseArm % 6 : baseArm;
                int repairKinds = adaptive ? 3 : 2;
                double reward = 0.25;
                long started = Stopwatch.GetTimestamp();
                long repairStart = 0;
                worker.Attempts[arm]++;
                try
                {
                    bool replaced = false;
                    int[] victims = [];
                    if (!fresh && ejection && step % 3 != 0) Eject(state,worker,random);
                    else if (!fresh)
                    {
                        victims = ChooseDestroy(state, arm, repairKinds, random, failureMode,
                            current.EligibleSlot, w, step, stats, out replaced);
                        foreach (int id in victims) state.Remove(id);
                    }
                    bool refine=learn && stale>=3;
                    int strategy=arm/3 % repairKinds;
                    int? failed = null;
                    if (replaced) repairStart = Stopwatch.GetTimestamp();
                    if (strategy==2) Regret(state,worker,random,refine);
                    else failed = Repair(state,strategy==1,worker,random,refine,fidelity && refine,stats);
                    if (replaced)
                    {
                        stats!.RepairTicks += Stopwatch.GetTimestamp() - repairStart;
                        repairStart = 0;
                    }
                    if (stats != null && failed.HasValue) stats.FailedSlots++;
                    var child = new RetainedState(state, stats == null ? null : failed, replaced || current.FromReplacement);
                    Trace?.Invoke(arm,victims,current,child);
                    double deficit = state.MissingArea;
                    worker.SmallestDeficit = Math.Min(worker.SmallestDeficit, deficit);
                    if (deficit == 0)
                    {
                        worker.Completed[arm]++;
                        if (replaced) stats!.Completed++;
                        lock (gate)
                        {
                            if (count == output.Count && output.TryPublish(state.Placed, token,
                                state.Slots.Max(id => state.Bounds(id).Right)))
                            {
                                worker.Gains[arm]++;
                                reward=12;
                                timeBest = watch.Elapsed.TotalSeconds;
                                firstGain ??= timeBest;
                                if (replaced) stats!.Direct++;
                                else if (current.FromReplacement) stats!.Inherited++;
                            }
                        }
                    }
                    else if (deficit < best.State.MissingArea)
                    {
                        best = current = child;
                        if (replaced) stats!.Partial++;
                        else if (child.FromReplacement) stats!.InheritedPartial++;
                        reward=5;
                        worker.Improved++; stale = 0;
                    }
                    else
                    {
                        stale++;
                        if (deficit < current.State.MissingArea) reward=2;
                        current = current.AfterTrial(child, best, deficit, stale, random);
                        if (learn && stale%16==0)
                        {
                            current=new(new SearchState(space,incumbent,end,token,worker.Geometry));
                            worker.Restarts++;
                        }
                    }
                }
                catch (OperationCanceledException) { break; }
                catch (IOException) { break; }
                catch (UnauthorizedAccessException) { break; }
                catch (InvalidDataException) { current = best; }
                finally
                {
                    if (repairStart != 0) stats!.RepairTicks += Stopwatch.GetTimestamp() - repairStart;
                    worker.Seconds[arm] += Stopwatch.GetElapsedTime(started).TotalSeconds;
                    if (learn) worker.Weights[arm] = 0.8*worker.Weights[arm]+0.2*reward;
                }
            }
        });
    }

    public string Metrics(double constructionBest)
    {
        var arms=Enumerable.Range(0,workers[0].Attempts.Length);
        string first = firstGain?.ToString("F6", CultureInfo.InvariantCulture) ?? "none";
        string profile = $" first_gain_s={first} repair_clip_calls={workers.Sum(w=>w.Geometry.ClipCalls)} repair_candidates={workers.Sum(w=>w.Geometry.Candidates)}";
        if (failures.Length != 0) profile += FailureStats.Metrics(failures);
        string contactMetrics = $" contact_probes={workers.Sum(w=>w.ContactProbes)} contact_fits={workers.Sum(w=>w.ContactFits)}" + profile;
        string Sum(Func<Worker,int[]> select) => string.Join(',', arms.Select(i => workers.Sum(w => select(w)[i])));
        string times = string.Join(',', arms.Select(i => workers.Sum(w=>w.Seconds[i]).ToString("F3",CultureInfo.InvariantCulture)));
        string details = FormattableString.Invariant($" restarts={workers.Sum(w=>w.Restarts)} refine_probes={workers.Sum(w=>w.RefineProbes)} refine_fits={workers.Sum(w=>w.RefineFits)} ejections={workers.Sum(w => w.Ejections)} direct_contacts={workers.Sum(w => w.DirectInsertions)} missed_contacts={workers.Sum(w => w.MissedContacts)} min_missing_area={workers.Min(w => w.SmallestDeficit):F3} repair_nfp_requests={space.Cache.Requests-cacheRequests} repair_nfp_misses={space.Cache.Builds-cacheMisses}");
        return FormattableString.Invariant($"initial_n={startCount} gain_n={output.Count-startCount} gain_WA={(output.Count-startCount)*space.Problem.SetArea:F6} time_best_s={Math.Max(timeBest,constructionBest):F6} op_attempts={Sum(w=>w.Attempts)} op_complete={Sum(w=>w.Completed)} op_gains={Sum(w=>w.Gains)} op_seconds={times} partial_improvements={workers.Sum(w=>w.Improved)} failed_type_probes={workers.Sum(w=>w.FailedTypes)} repair_clip_worker_s={workers.Sum(w=>w.Geometry.ClipTicks)/(double)Stopwatch.Frequency:F6} repair_checks={workers.Sum(w=>w.Geometry.CollisionChecks)}") + details + contactMetrics;
    }
}
