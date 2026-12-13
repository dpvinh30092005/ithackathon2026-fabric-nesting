using System.Diagnostics;

namespace Nesting;

internal static class FailureDestroy
{
    // Step-local streams. Uniform selection cannot consume a proposal or an LNS draw.
    internal static Random Proposals(int seed, int worker, int step) =>
        new(unchecked(seed + 1009 * worker + 104729 * step + 0x213b765));
    internal static Random Selection(int seed, int worker, int step) =>
        new(unchecked(seed + 1009 * worker + 104729 * step + 0x573b117));

    // The failure identifies a slot, not the position of an earlier probe.
    internal static Candidate[] Generate(SearchState state, RepairSpace space, int failedSlot, int cap,
        Random proposals, Deadline end, CancellationToken token, FailureStats stats,
        Action<Blf.Item,int[]>? audit = null)
    {
        end.Check(token);
        if (state[failedSlot].HasValue || cap <= 0) return [];
        var occupied = state.Slots.Where(i => state[i].HasValue).ToArray();
        if (occupied.Length == 0) return [];
        var bank = space.Bank(state.TypeOf(failedSlot));
        var sheet = space.Problem.Sheet;
        var actions = new List<Candidate>();
        bool cold = true;
        for (int sample = 0; sample < 16; sample++)
        {
            end.Check(token);
            var r = bank[proposals.Next(bank.Count)];
            double xmax = sheet.Right - r.Width, ymax = sheet.Top - r.Height;
            if (xmax < 0 || ymax < 0) continue;
            // Same edge anchors as Eject, without restoring the sampled piece.
            var b = state.Bounds(occupied[proposals.Next(occupied.Length)]);
            double x = (sample % 4) switch { 0 => b.Right + 1.003, 1 => b.Left - r.Width - 1.003,
                2 => xmax, _ => b.Left };
            double y = proposals.Next(5) switch { 0 => 0, 1 => ymax, 2 => b.Top + 1.003,
                3 => b.Bottom - r.Height - 1.003, _ => b.Bottom };
            var lower = new Point(Math.Clamp(x, 0, xmax), Math.Clamp(y, 0, ymax));
            var item = Blf.FromPose(r, r.Pose(lower, 1 + failedSlot / space.SlotTypes.Length));
            stats.Poses++;
            if (!sheet.Contains(item.Shape.Bounds, 1e-9)) continue;
            long start = Stopwatch.GetTimestamp();
            var blocked = state.Blockers(item);
            long ticks = Stopwatch.GetTimestamp() - start;
            stats.QueryTicks += ticks;
            if (cold) stats.FirstQueryTicks += ticks; // Includes lazy rebuild on the pre-destroy clone.
            cold = false;
            stats.Queries++;
            if (blocked.Length == 0) stats.Feasible++;
            audit?.Invoke(item, blocked);
            AddAction(actions, state, space, blocked, cap);
        }
        end.Check(token);
        stats.Actions += actions.Count;
        return actions.ToArray();
    }

    internal static void AddAction(List<Candidate> actions, SearchState state, RepairSpace space,
        int[] blocked, int cap)
    {
        var ids = blocked.Distinct().Order().ToArray();
        if (ids.Length == 0 || ids.Length > cap || actions.Any(a => ids.AsSpan().SequenceEqual(a.Victims))) return;
        actions.Add(new(ids, ids.Sum(i => space.Problem.Types[state.TypeOf(i)].Area)));
    }

    internal static int[] Select(Candidate[] actions, Random? uniform)
    {
        if (actions.Length == 0) return [];
        if (uniform != null) return actions[uniform.Next(actions.Length)].Victims;
        static int Compare(Candidate a, Candidate b)
        {
            int order = a.Area.CompareTo(b.Area);
            if (order == 0) order = a.Victims.Length.CompareTo(b.Victims.Length);
            return order != 0 ? order : a.Victims.AsSpan().SequenceCompareTo(b.Victims);
        }
        return actions.Min(Comparer<Candidate>.Create(Compare))!.Victims;
    }
}
