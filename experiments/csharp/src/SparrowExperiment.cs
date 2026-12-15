using System.Diagnostics;

namespace Nesting;

internal sealed class SparrowExperiment(Problem problem, Output output, SparrowProcess worker,
    Deadline cooperative, Deadline hard, Deadline end, Stopwatch watch, int seed, CancellationToken token)
{
    internal SparrowMetrics Metrics { get; } = new();

    internal string Accept(SparrowRequest request, SparrowResponse response)
    {
        if (token.IsCancellationRequested) return "cancelled";
        if (response.Expired || cooperative.Remaining <= TimeSpan.Zero || output.Count != request.Target - 1)
            return "expired";
        long start = Stopwatch.GetTimestamp();
        Placement[] candidate;
        try { candidate = SparrowGeometry.Reconstruct(request, response); }
        catch (InvalidDataException) { return "malformed"; }
        finally { Metrics.ConversionMs += Stopwatch.GetElapsedTime(start).TotalMilliseconds; }

        // Keep a finalization reserve even if a previous validation was unusually slow.
        double reserveMs = Math.Max(250, 2 * Metrics.MaxValidationMs);
        if (cooperative.Remaining <= TimeSpan.Zero || hard.Remaining <= TimeSpan.Zero ||
            end.Remaining.TotalMilliseconds < reserveMs + 500)
            return "expired";
        start = Stopwatch.GetTimestamp();
        try
        {
            // This is the only publication path. Even proxy loss zero can throw here.
            if (!output.TryPublish(candidate, token)) return "rejected";
            Metrics.Gains++;
            Metrics.LastGain = watch.Elapsed.TotalSeconds;
            return "published";
        }
        catch (InvalidDataException) { return "rejected"; }
        catch (OperationCanceledException) { return token.IsCancellationRequested ? "cancelled" : "expired"; }
        catch (IOException) { return "publication_failed"; }
        catch (UnauthorizedAccessException) { return "publication_failed"; }
        finally
        {
            double ms = Stopwatch.GetElapsedTime(start).TotalMilliseconds;
            Metrics.MaxValidationMs = Math.Max(Metrics.MaxValidationMs, ms);
            Metrics.ValidationMs += ms;
        }
    }

    public async Task RunAsync()
    {
        int attempt = 0;
        while (output.Count != problem.UpperBound && attempt < 2)
        {
            if (token.IsCancellationRequested) { Metrics.Status = "cancelled"; break; }
            double reserveMs = Math.Max(250, 2 * Metrics.MaxValidationMs);
            if (cooperative.Remaining.TotalMilliseconds < reserveMs ||
                end.Remaining.TotalMilliseconds < reserveMs + 500)
            {
                Metrics.Status = "expired";
                break;
            }
            var parent = output.Best;
            // Match the worker's quadratic tracker limit before materializing the request.
            if (parent.Poses.Length + problem.Types.Sum(p => p.Quantity) > 4096)
            {
                Metrics.Status = "tracker_capacity";
                break;
            }
            long start = Stopwatch.GetTimestamp();
            uint stream = unchecked((uint)(seed + 104729 * Metrics.Attempts));
            var request = SparrowGeometry.Request(problem, parent, stream, (long)cooperative.Remaining.TotalMilliseconds);
            Metrics.ConversionMs += Stopwatch.GetElapsedTime(start).TotalMilliseconds;
            if (cooperative.Remaining.TotalMilliseconds < 250) { Metrics.Status = "expired"; break; }
            attempt++;
            Metrics.Attempts++;
            var (status, reply) = await worker.SeparateAsync(request, cooperative, hard, Metrics, token);
            if (reply != null) status = Accept(request, reply);
            Metrics.Record(reply, request.Target, status);
            if (status == "published") attempt = 0;
            else if (status != "rejected") break;
        }
    }
}
