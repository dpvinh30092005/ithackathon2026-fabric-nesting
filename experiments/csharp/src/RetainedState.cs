namespace Nesting;

// Retained poses are never edited. Acceptance and rollback move the whole value.
internal readonly record struct RetainedState(SearchState State, int? FailedSlot = null, bool FromReplacement = false)
{
    public int? EligibleSlot => FailedSlot is int id && (uint)id < State.Capacity && !State[id].HasValue
        ? id : null;

    internal RetainedState AfterTrial(RetainedState child, RetainedState best, double deficit, int stale, Random random)
    {
        // Preserve the original draw even when an eighth-step reset follows.
        var accepted = deficit <= State.MissingArea || random.NextDouble() < 0.06 ? child : this;
        return stale % 8 == 0 ? best : accepted;
    }
}
