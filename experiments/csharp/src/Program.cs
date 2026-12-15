using System.Text.Json;
using Nesting;
using System.Diagnostics;
using System.Globalization;

var watch = Stopwatch.StartNew();
var deadline = new Deadline(TimeSpan.FromSeconds(105));
try
{
    if (args is ["--inspect", var input])
    {
        var p = Problem.Parse(File.ReadAllBytes(input), deadline);
        Console.WriteLine(JsonSerializer.Serialize(new { types = p.Types.Length, p.SetArea, p.UpperBound }));
        return 0;
    }
    if (args is ["--validate", var source, var layout])
    {
        var problem = Problem.Parse(File.ReadAllBytes(source), deadline);
        try
        {
            int n = Validator.Check(problem, File.ReadAllBytes(layout), deadline);
            Console.WriteLine(JsonSerializer.Serialize(new { valid = true, n, WA = problem.Sheet.Right * problem.Sheet.Top - n * problem.SetArea }));
            return 0;
        }
        catch (Exception error) when (error is InvalidDataException or JsonException)
        {
            Console.WriteLine(JsonSerializer.Serialize(new { valid = false, n = 0, WA = problem.Sheet.Right * problem.Sheet.Top, error = error.Message }));
            return 1;
        }
    }
    if (args.Length >= 2 && !args[0].StartsWith("--", StringComparison.Ordinal))
    {
        string inputPath = args[0], outputPath = args[1];
        double budget = 60, constructionSeconds = 12;
        int threads = 2, seed = 1;
        bool safeOnly = false;
        string phase = "c1";
        for (int i = 2; i < args.Length; i++)
        {
            if (args[i] == "--safe-only") { safeOnly = true; continue; }
            if (i + 1 >= args.Length) throw new InvalidDataException("Missing option value.");
            switch (args[i++])
            {
                case "--time": budget = double.Parse(args[i], CultureInfo.InvariantCulture); break;
                case "--construction-seconds": constructionSeconds = double.Parse(args[i], CultureInfo.InvariantCulture); break;
                case "--threads": threads = int.Parse(args[i], CultureInfo.InvariantCulture); break;
                case "--seed": seed = int.Parse(args[i], CultureInfo.InvariantCulture); break;
                case "--phase": phase = args[i]; break;
                default: throw new InvalidDataException("Unknown solver option.");
            }
        }
        if (!(budget >= 1 && budget <= 110) || !(constructionSeconds > 0 && constructionSeconds <= 12) || threads is < 1 or > 16)
            throw new InvalidDataException("Unsupported time or thread budget.");
        var failureMode = phase switch
        {
            "lns-failure-random" => FailureMode.Uniform,
            "lns-failure-ranked" => FailureMode.Ranked,
            _ => FailureMode.Off
        };
        if (phase == "e0-sparrow" && threads != 2)
            throw new InvalidDataException("The E0 experiment requires two workers.");
        if ((failureMode == FailureMode.Off && phase is not ("c1" or "repeat" or "lns" or "lns-restart" or "lns-eject" or "adaptive" or "adaptive-mix" or "fidelity" or "e0-sparrow")) || (safeOnly && phase != "c1"))
            throw new InvalidDataException("Unsupported search configuration.");
        deadline = deadline.Within(TimeSpan.FromSeconds(budget));
        if (string.Equals(Path.GetFullPath(inputPath), Path.GetFullPath(outputPath),
            OperatingSystem.IsWindows() ? StringComparison.OrdinalIgnoreCase : StringComparison.Ordinal))
            throw new InvalidDataException("Input and output paths must differ.");
        var problem = Problem.Parse(File.ReadAllBytes(inputPath), deadline);
        var output = new Output(problem, deadline, outputPath == "-" ? null : outputPath);
        using var cancellation = new CancellationTokenSource();
        ConsoleCancelEventHandler cancel = (_, e) => { e.Cancel = true; cancellation.Cancel(); };
        Console.CancelKeyPress += cancel;
        int exitCode = 0;
        try
        {
            var search = deadline.Within(TimeSpan.FromSeconds(Math.Min(constructionSeconds, budget * 0.85)));
            var construction = new Construction(problem, output, search, watch, threads, seed, cancellation.Token);
            construction.Run(safeOnly);
            string metrics = construction.Metrics();
            int initial = output.Count;
            var improve = deadline.Within(TimeSpan.FromSeconds(Math.Min(101, budget * 0.95)));
            if (phase == "repeat")
            {
                construction.Repeat(improve);
                metrics = construction.Metrics() + $" initial_n={initial} gain_n={output.Count-initial}";
            }
            else if (phase == "e0-sparrow")
            {
                // Small synthetic budgets must still leave time to reap and finalize.
                double killAt = Math.Min(Math.Min(101, budget * 0.95), budget - 1);
                double stopAt = Math.Min(Math.Min(99, budget * 55 / 60), killAt - 0.2);
                var cooperative = deadline.Within(TimeSpan.FromSeconds(stopAt));
                var experiment = new SparrowExperiment(problem, output, SparrowProcess.Local(),
                    cooperative, deadline.Within(TimeSpan.FromSeconds(killAt)), deadline, watch, seed, cancellation.Token);
                experiment.RunAsync().GetAwaiter().GetResult();
                metrics += experiment.Metrics.Summary(initial, construction.TimeBest);
                if (experiment.Metrics.Status is "publication_failed" or "cleanup_failed") exitCode = 2;
            }
            else if (phase != "c1")
            {
                var repair = new Alns(new RepairSpace(problem, construction), output, improve, watch, threads, seed, cancellation.Token);
                repair.Run(phase == "lns-restart", phase == "lns-eject", phase is "adaptive" or "adaptive-mix" or "fidelity", phase == "fidelity", phase == "adaptive-mix", failureMode);
                metrics += " " + repair.Metrics(construction.TimeBest);
            }
            Console.Error.WriteLine(metrics + $" final_n={output.Count} peak_working_set_bytes={Process.GetCurrentProcess().PeakWorkingSet64}");
        }
        finally { Console.CancelKeyPress -= cancel; }
        long finish = Stopwatch.GetTimestamp();
        if (outputPath == "-") output.WriteTo(Console.OpenStandardOutput());
        if (phase == "e0-sparrow")
            Console.Error.WriteLine(FormattableString.Invariant(
                $"final_write_ms={Stopwatch.GetElapsedTime(finish).TotalMilliseconds:F3} remaining_ms={deadline.Remaining.TotalMilliseconds:F3}"));
        return exitCode;
    }
    Console.Error.WriteLine("Usage: Nesting input.json <output.json|-> | --inspect input.json | --validate input.json layout.json");
    return 2;
}
catch (Exception e) when (e is IOException or UnauthorizedAccessException or InvalidDataException or JsonException or OperationCanceledException or FormatException or OverflowException)
{
    Console.Error.WriteLine(e.Message);
    return 2;
}
