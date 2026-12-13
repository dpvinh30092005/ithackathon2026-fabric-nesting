using System.Diagnostics;

namespace Nesting;

internal sealed class FailureStats
{
    public int Inserts, FailedSlots, Eligible, Attempts, Poses, Queries, Feasible, Actions, Fallbacks;
    public int Replacements, Victims, Direct, Inherited, Completed, Partial, InheritedPartial;
    public double RemovedArea;
    public long QueryTicks, FirstQueryTicks, GenerationTicks, SelectionTicks, RepairTicks;

    public static string Metrics(FailureStats[] workers)
    {
        int Count(Func<FailureStats,int> field) => workers.Sum(field);
        double Seconds(Func<FailureStats,long> field) => workers.Sum(field) / (double)Stopwatch.Frequency;
        string insertions = $" greedy_inserts={Count(w=>w.Inserts)}";
        return FormattableString.Invariant($" failed_slots={Count(w=>w.FailedSlots)} eligible_slots={Count(w=>w.Eligible)} replacement_attempts={Count(w=>w.Attempts)} generated_poses={Count(w=>w.Poses)} blocker_queries={Count(w=>w.Queries)} free_poses={Count(w=>w.Feasible)} distinct_actions={Count(w=>w.Actions)} empty_fallbacks={Count(w=>w.Fallbacks)} replacements={Count(w=>w.Replacements)} victims={Count(w=>w.Victims)} removed_area={workers.Sum(w=>w.RemovedArea):F6}") +
            FormattableString.Invariant($" blocker_worker_s={Seconds(w=>w.QueryTicks):F9} cold_blocker_worker_s={Seconds(w=>w.FirstQueryTicks):F9} generation_worker_s={Seconds(w=>w.GenerationTicks):F9} selection_worker_s={Seconds(w=>w.SelectionTicks):F9} replacement_repair_worker_s={Seconds(w=>w.RepairTicks):F6} replacement_complete={Count(w=>w.Completed)} direct_gains={Count(w=>w.Direct)} inherited_gains={Count(w=>w.Inherited)} direct_partial={Count(w=>w.Partial)} inherited_partial={Count(w=>w.InheritedPartial)}") + insertions;
    }
}
