using System.ComponentModel;
using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Nesting;

internal sealed class SparrowProcess(Func<ProcessStartInfo> startInfo)
{
    internal const int MessageLimit = 8 * 1024 * 1024;
    internal static readonly JsonSerializerOptions Wire = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow
    };

    public static SparrowProcess Local() => new(() => new ProcessStartInfo(
        Environment.GetEnvironmentVariable("NESTING_E0_WORKER") ??
        Path.Combine(AppContext.BaseDirectory, OperatingSystem.IsWindows() ? "sparrow-e0.exe" : "sparrow-e0")));

    // Continue draining after the limit. Stopping at the limit can block the child on write.
    private static async Task<byte[]?> Drain(Stream stream, int limit)
    {
        using var bytes = new MemoryStream();
        byte[] buffer = new byte[16384];
        bool overflow = false;
        int count;
        while ((count = await stream.ReadAsync(buffer)) != 0)
        {
            overflow |= bytes.Length + count > limit;
            if (!overflow) bytes.Write(buffer, 0, count);
        }
        return overflow ? null : bytes.ToArray();
    }

    private static async Task<bool> Send(Stream stream, byte[] message)
    {
        try
        {
            await stream.WriteAsync(message);
            await stream.WriteAsync(new byte[] { 10 });
            await stream.FlushAsync();
            return true;
        }
        catch (IOException) { return false; }
    }

    private static TimeSpan Remaining(Deadline d) => d.Remaining > TimeSpan.Zero
        ? TimeSpan.FromMilliseconds(Math.Max(0, d.Remaining.TotalMilliseconds)) : TimeSpan.Zero;

    public async Task<(string Status, SparrowResponse? Response)> SeparateAsync(
        SparrowRequest request, Deadline cooperative, Deadline hard, SparrowMetrics metrics, CancellationToken token)
    {
        // Even the shortest complete pose needs more than 40 bytes.
        if (request.Poses.Length > MessageLimit / 40) return ("oversize_request", null);
        var message = JsonSerializer.SerializeToUtf8Bytes(request, Wire);
        if (message.Length >= MessageLimit) return ("oversize_request", null);
        if (token.IsCancellationRequested) return ("cancelled", null);
        if (cooperative.Remaining.TotalMilliseconds < 250 || hard.Remaining <= TimeSpan.Zero)
            return ("expired", null);
        var info = startInfo();
        info.UseShellExecute = false;
        info.CreateNoWindow = true;
        info.RedirectStandardInput = info.RedirectStandardOutput = info.RedirectStandardError = true;
        info.Environment["RAYON_NUM_THREADS"] = "2";
        using var process = new Process { StartInfo = info };
        try
        {
            if (!process.Start()) return ("worker_failed", null);
        }
        catch (Win32Exception error)
        {
            Console.Error.WriteLine($"e0_start_error={error.NativeErrorCode}");
            return ("worker_failed", null);
        }

        var watch = Stopwatch.StartNew();
        var stdout = Drain(process.StandardOutput.BaseStream, MessageLimit);
        var stderr = Drain(process.StandardError.BaseStream, 65536);
        var input = process.StandardInput.BaseStream;
        var sent = Send(input, message);
        var exited = process.WaitForExitAsync();
        var complete = Task.WhenAll(exited, stdout, stderr, sent);
        bool late = false;
        long shutdown = 0;
        try
        {
            using var signal = CancellationTokenSource.CreateLinkedTokenSource(token);
            var stop = Task.Delay(Remaining(cooperative), signal.Token);
            if (await Task.WhenAny(complete, stop) != complete)
            {
                late = true;
                shutdown = Stopwatch.GetTimestamp();
                // A completed request keeps stdin open for precisely this stop signal.
                if (sent.IsCompleted) input.Close();
                var grace = Remaining(hard);
                if (token.IsCancellationRequested && grace.TotalMilliseconds > 100)
                    grace = TimeSpan.FromMilliseconds(100);
                if (await Task.WhenAny(complete, Task.Delay(grace)) != complete)
                {
                    if (!process.HasExited)
                    {
                        metrics.Forced++;
                        try { process.Kill(entireProcessTree: true); }
                        catch (InvalidOperationException) when (process.HasExited) { }
                    }
                    if (await Task.WhenAny(complete, Task.Delay(500)) != complete)
                        return ("cleanup_failed", null);
                }
            }
            signal.Cancel();
            await complete;
            metrics.Reaped++;
            Console.Error.WriteLine($"e0_pid={process.Id} exit={process.ExitCode} stderr_bytes={stderr.Result?.Length ?? -1}");
            if (token.IsCancellationRequested) return ("cancelled", null);
            if (late || cooperative.Remaining <= TimeSpan.Zero || hard.Remaining <= TimeSpan.Zero)
                return ("expired", null);
            if (process.ExitCode != 0 || !sent.Result)
            {
                if (stderr.Result is { Length: > 0 } log)
                    Console.Error.WriteLine($"e0_worker_error={JsonSerializer.Serialize(System.Text.Encoding.UTF8.GetString(log, 0, Math.Min(log.Length, 512)))}");
                return ("worker_failed", null);
            }
            var data = stdout.Result;
            if (data == null || data.Length == 0 || data[^1] != 10) return ("malformed", null);
            var result = JsonSerializer.Deserialize<SparrowResponse>(data, Wire);
            if (result == null) return ("malformed", null);
            return result.Expired || cooperative.Remaining <= TimeSpan.Zero
                ? ("expired", null) : ("candidate", result);
        }
        catch (JsonException) { return ("malformed", null); }
        catch (AggregateException error) when (error.InnerExceptions.All(e => e is Win32Exception or InvalidOperationException))
        {
            Console.Error.WriteLine($"e0_tree_errors={error.InnerExceptions.Count}");
            return ("cleanup_failed", null);
        }
        catch (IOException) { return (token.IsCancellationRequested ? "cancelled" : late ? "expired" : "worker_failed", null); }
        catch (Win32Exception error)
        {
            Console.Error.WriteLine($"e0_process_error={error.NativeErrorCode}");
            return ("cleanup_failed", null);
        }
        finally
        {
            if (shutdown != 0) metrics.ShutdownMs += Stopwatch.GetElapsedTime(shutdown).TotalMilliseconds;
            metrics.WorkerMs += watch.Elapsed.TotalMilliseconds;
        }
    }
}
