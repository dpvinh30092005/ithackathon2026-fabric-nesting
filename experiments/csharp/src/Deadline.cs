namespace Nesting;

internal sealed class Deadline
{
    private readonly TimeProvider clock;
    private readonly long start;
    private readonly TimeSpan budget;
    public Deadline(TimeSpan budget, TimeProvider? clock = null)
    {
        if (budget <= TimeSpan.Zero || budget > TimeSpan.FromSeconds(110)) throw new ArgumentOutOfRangeException(nameof(budget));
        this.clock = clock ?? TimeProvider.System;
        this.budget = budget;
        start = this.clock.GetTimestamp();
    }
    public TimeSpan Remaining => budget - clock.GetElapsedTime(start);
    private Deadline(Deadline parent, TimeSpan cap)
    {
        clock = parent.clock; start = parent.start; budget = cap < parent.budget ? cap : parent.budget;
    }
    public Deadline Within(TimeSpan cap) => new(this, cap);
    public void Check(CancellationToken token = default)
    {
        token.ThrowIfCancellationRequested();
        if (Remaining <= TimeSpan.Zero) throw new OperationCanceledException("Wall-clock deadline reached.");
    }
}
