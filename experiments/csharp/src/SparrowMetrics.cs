namespace Nesting;

internal sealed class SparrowMetrics
{
    public int Attempts, Gains, Rejections, Malformed, Failures, Forced, Reaped;
    public double ConversionMs, WorkerMs, ValidationMs, ShutdownMs, LastGain;
    public double MaxValidationMs;
    public string Status = "no_attempt";

    public void Record(SparrowResponse? response, int target, string status)
    {
        Status = status;
        if (status == "rejected") Rejections++;
        if (status == "malformed") Malformed++;
        if (status is "worker_failed" or "cleanup_failed" or "publication_failed") Failures++;
        Console.Error.WriteLine(FormattableString.Invariant(
            $"e0_target={target} attempt={Attempts} outcome={status} initial_loss={response?.InitialLoss} loss={response?.Loss} moves={response?.Moves} evaluations={response?.Evaluations} iterations={response?.Iterations} child_ms={response?.ElapsedMs}"));
    }

    public string Summary(int initial, double constructionBest) => FormattableString.Invariant(
        $" initial_n={initial} gain_n={Gains} time_best_s={Math.Max(LastGain, constructionBest):F6} e0_status={Status} attempts={Attempts} rejected_external={Rejections} malformed={Malformed} worker_failures={Failures} forced={Forced} reaped={Reaped} conversion_ms={ConversionMs:F3} worker_ms={WorkerMs:F3} validation_ms={ValidationMs:F3} max_validation_ms={MaxValidationMs:F3} shutdown_ms={ShutdownMs:F3}");
}
