using System.Diagnostics;
using System.Text;
using System.Text.Json;
using Xunit;
using Xunit.Abstractions;

namespace Nesting.Tests;

public sealed class SparrowExperimentTests(ITestOutputHelper log)
{
    private const string Square = """{"L":20,"W":10,"pieces":[{"id":"s","quantity":1,"vertices":[[0,0],[5,0],[5,5],[0,5]]}]}""";
    private static Problem Parse(string s) => Problem.Parse(Encoding.UTF8.GetBytes(s));
    private static Deadline Clock(double seconds = 10) => new(TimeSpan.FromSeconds(seconds));
    private static Placement At(double x, double y, int type = 0, int set = 1, double angle = 0) =>
        new(type, set, new(x, y), angle);
    private static int Check(Problem p, params Placement[] poses) =>
        Validator.Check(p, Output.Serialize(p, poses, Clock()), Clock());
    private static byte[] Snapshot(Output o)
    {
        using var stream = new MemoryStream();
        o.WriteTo(stream);
        return stream.ToArray();
    }
    private static SparrowResponse Reply(SparrowRequest r, params SparrowPose[] poses) =>
        new(r.Target, poses, r.Width + 2, r.Height + 2, 1, 0, 1, 1, 1, 1, false);

    [Theory]
    [InlineData(1, 8982546.018366)]
    [InlineData(2, 8965092.036732)]
    public void A01_A02_StatementLayouts(int n, double wa)
    {
        string root = Path.GetFullPath("../../../../../../tools/tests/fixtures", AppContext.BaseDirectory);
        var p = Problem.Parse(File.ReadAllBytes(Path.Combine(root, "example_input.json")));
        var bytes = File.ReadAllBytes(Path.Combine(root, $"example_output_n{n}.json"));
        Assert.Equal(n, Validator.Check(p, bytes, Clock()));
        Assert.Equal(wa, p.Sheet.Right * p.Sheet.Top - n * p.SetArea, 6);
    }

    [Fact]
    public void A03_A04_A05_A06_ExactFitAndGap()
    {
        var p = Parse(Square.Replace("20", "5").Replace("10", "5"));
        Assert.Equal(1, Check(p, At(0, 0)));
        Assert.Throws<InvalidDataException>(() => Check(p, At(-0.001, 0)));
        p = Parse(Square);
        Assert.Equal(2, Check(p, At(0, 0), At(6, 0, set: 2)));
        Assert.Throws<InvalidDataException>(() => Check(p, At(0, 0), At(5.999, 0, set: 2)));
    }

    [Fact]
    public void A07_A08_AnalyticCircleGap()
    {
        var p = Parse("""{"L":5,"W":2,"pieces":[{"id":"c","quantity":2,"radius":1}]}""");
        Assert.Equal(1, Check(p, At(1, 1), At(4, 1)));
        Assert.Equal(1, Check(p, At(1, 1), At(3.9999995, 1)));
        Assert.Throws<InvalidDataException>(() => Check(p, At(1, 1), At(3.999, 1)));
    }

    [Fact]
    public void A09_A10_ContainmentAndConcavePocket()
    {
        var p = Parse("""{"L":12,"W":12,"pieces":[{"id":"a","quantity":1,"vertices":[[0,0],[12,0],[12,12],[0,12]]},{"id":"b","quantity":1,"vertices":[[0,0],[2,0],[2,2],[0,2]]}]}""");
        Assert.Throws<InvalidDataException>(() => Check(p, At(0, 0), At(5, 5, 1)));
        p = Parse("""{"L":12,"W":12,"pieces":[{"id":"u","quantity":1,"vertices":[[0,0],[12,0],[12,12],[9,12],[9,3],[3,3],[3,12],[0,12]]},{"id":"c","quantity":1,"radius":1}]}""");
        Assert.Equal(1, Check(p, At(0, 0), At(5, 5, 1)));
        Assert.Throws<InvalidDataException>(() => Check(p, At(0, 0), At(4.999, 5, 1)));
        Assert.Throws<InvalidDataException>(() => Check(p, At(0, 0), At(1.5, 5, 1)));
    }

    [Fact]
    public void A11_A19_RigidTransformFromLargeInputOrigin()
    {
        var p = Parse("""{"L":6000,"W":1500,"pieces":[{"id":"a","quantity":1,"vertices":[[1000000000,-1000000000],[1000000027.25,-1000000000],[1000000017.05,-999999992.8],[1000000013,-999999997],[1000000000,-999999989]]}]}""");
        var o = new Output(p, Clock());
        var a = At(5900.123456, 1450.654321, angle: 1.274);
        Assert.True(o.TryPublish([a]));
        var r = SparrowGeometry.Request(p, o.Best, 1, 4000);
        Assert.Equal(0, r.Vertices[0][0][0]);
        Assert.Equal(27.25, r.Vertices[0][1][0]);
        Assert.Equal(a.Angle, r.Poses[0].Radians);
        var b = r.Poses[0] with { X = 200 };
        var poses = SparrowGeometry.Reconstruct(r, Reply(r, r.Poses[0], b));
        Assert.Equal(a, poses[0]);
        Assert.Equal(2, Check(p, poses));
        Assert.Equal(1, Validator.Check(p, Snapshot(o), Clock()));
    }

    [Theory]
    [InlineData("[[0,0],[0,5],[5,5],[5,0]]")]
    [InlineData("[[0,0],[5,5],[5,0],[0,5]]")]
    [InlineData("[[0,0],[6,0],[6,6],[0,6]]")]
    [InlineData("[[0,0],[5,0],[5,5]]")]
    public void A12_A13_RejectReflectionReorderingScalingAndOmission(string ring)
    {
        var bytes = Encoding.UTF8.GetBytes("{\"placements\":[{\"piece_id\":\"s\",\"set_id\":1,\"vertices\":" + ring + "}]}");
        Assert.Throws<InvalidDataException>(() => Validator.Check(Parse(Square), bytes, Clock()));
    }

    [Fact]
    public void A11_ValidateReconstructedRingsIndependentlyOfDrift()
    {
        var p = Parse("""{"L":6000,"W":1500,"pieces":[{"id":"p","quantity":1,"vertices":[[0,0],[27.25,0],[17.05,7.2],[13,3],[0,11]]}]}""");
        var req = SparrowGeometry.Request(p, new Output(p, Clock()).Best, 1, 4000);
        var path = Environment.GetEnvironmentVariable("NESTING_E0_ROUNDTRIPS");
        var samples = path == null ? new[] { new SparrowPose(0, 80.12346, 40.65432, 0.37, false) }
            : JsonSerializer.Deserialize<SparrowPose[]>(File.ReadAllBytes(path), SparrowProcess.Wire)!;
        Assert.Equal(path == null ? 1 : 1000, samples.Length);
        foreach (var pose in samples)
            Assert.Equal(1, Check(p, SparrowGeometry.Reconstruct(req, Reply(req, pose))));
        log.WriteLine($"validated independent reconstructed rings={samples.Length}");
    }

    [Fact]
    public void A14_OriginalCollinearVerticesAreRetained()
    {
        var vertices = Enumerable.Range(0, 254).Select(x => new[] { x, 0 }).Append([253, 2]).Append([0, 2]);
        var p = Problem.Parse(JsonSerializer.SerializeToUtf8Bytes(new { L = 300, W = 10, pieces = new[] { new { id = "p", quantity = 1, vertices } } }));
        Assert.Equal(256, SparrowGeometry.Request(p, new Output(p, Clock()).Best, 1, 4000).Vertices[0].Length);
        Assert.Equal(1, Check(p, At(0, 0)));
    }

    [Fact]
    public void A15_A16_A25_RegroupIdenticalCopiesAndRejectBadCounts()
    {
        var p = Parse("""{"L":100,"W":10,"pieces":[{"id":"a","quantity":2,"radius":1},{"id":"b","quantity":3,"radius":2}]}""");
        var o = new Output(p, Clock());
        Assert.True(o.TryPublish([At(3, 3), At(10, 3), At(17, 3, 1), At(24, 3, 1), At(31, 3, 1)]));
        var r = SparrowGeometry.Request(p, o.Best, 1, 5000);
        Assert.Equal(new[] { 4, 6 }, r.Demand);
        var all = r.Poses.Concat(r.Poses.Select(x => x with { X = x.X + 40 })).Reverse().ToArray();
        var reply = Reply(r, all);
        Assert.Equal(2, Check(p, SparrowGeometry.Reconstruct(r, reply)));
        foreach (var bad in new[] { all[1..], all.Append(all[0]).ToArray(), all.Skip(1).Append(all[^1]).ToArray(),
            all.Skip(1).Append(all[0] with { Reflected = true }).ToArray() })
            Assert.Throws<InvalidDataException>(() => SparrowGeometry.Reconstruct(r, reply with { Poses = bad }));
        Assert.Throws<InvalidDataException>(() => SparrowGeometry.Reconstruct(r, reply with { RawWidth = 101 }));
    }

    private static (Problem P, Output O, SparrowRequest R, SparrowExperiment E) Setup(
        SparrowProcess worker, Deadline end, string? path = null, CancellationToken token = default)
    {
        var p = Parse(Square);
        var o = new Output(p, end, path);
        Assert.True(o.TryPublish([At(7, 2)]));
        return (p, o, SparrowGeometry.Request(p, o.Best, 1, 5000),
            new(p, o, worker, end.Within(TimeSpan.FromSeconds(6)), end.Within(TimeSpan.FromSeconds(7)),
                end, Stopwatch.StartNew(), 1, token));
    }

    private static SparrowProcess Script(string code) => new(() => new ProcessStartInfo("python")
    {
        ArgumentList = { "-B", "-c", "import sys,time,subprocess;sys.stdin.buffer.readline();" + code }
    });

    private static string Print(SparrowResponse response) =>
        "print('" + JsonSerializer.Serialize(response, SparrowProcess.Wire) + "',flush=True)";

    public static IEnumerable<object[]> Workers()
    {
        yield return new object[] { "scripted" };
        if (Environment.GetEnvironmentVariable("NESTING_E0_WORKER") != null)
            yield return new object[] { "sparrow" };
    }

    [Theory]
    [MemberData(nameof(Workers))]
    public async Task A17_A27_ConcurrentIsolatedSeparationAndValidation(string mode)
    {
        async Task Run()
        {
            var (p, o, r, e) = Setup(SparrowProcess.Local(), Clock());
            var old = o.Best;
            var a = r.Poses.Single();
            var worker = mode == "sparrow" ? SparrowProcess.Local() :
                Script(Print(Reply(r, a, a with { X = 1 })));
            var end = Clock();
            var (status, result) = await worker.SeparateAsync(r, end.Within(TimeSpan.FromSeconds(5)), end, e.Metrics, default);
            Assert.Equal("candidate", status);
            Assert.NotNull(result);
            Assert.True(result.InitialLoss > 0 && result.Moves > 0);
            Assert.Equal(0, result.Loss);
            Assert.Equal("published", e.Accept(r, result));
            Assert.Equal(1, old.Count);
            Assert.Equal(2, Validator.Check(p, Snapshot(o), end));
            Assert.Equal(1, e.Metrics.Reaped);
            log.WriteLine($"{mode} initial={result.InitialLoss} final={result.Loss} moves={result.Moves} evals={result.Evaluations} worker_ms={e.Metrics.WorkerMs:F3} publish_ms={e.Metrics.ValidationMs:F3}");
        }
        await Task.WhenAll(Run(), Run());
    }

    [Fact]
    public async Task A18_A24_ImpossibleTargetKeepsEmptyCheckpoint()
    {
        var p = Parse(Square.Replace("20", "2").Replace("10", "2"));
        var end = Clock();
        var o = new Output(p, end);
        var e = new SparrowExperiment(p, o, new(() => throw new InvalidOperationException()), end, end, end, Stopwatch.StartNew(), 1, default);
        await e.RunAsync();
        Assert.Equal(0, e.Metrics.Attempts);
        Assert.Equal(0, Validator.Check(p, Snapshot(o), end));
    }

    [Fact]
    public async Task A19_A20_ZeroLossInvalidCandidatesNeverReplaceCheckpoint()
    {
        var (_, _, request, _) = Setup(SparrowProcess.Local(), Clock());
        var a = request.Poses[0];
        var (p, o, r, e) = Setup(Script(Print(Reply(request, a, a with { X = 1.00009 }))), Clock());
        var saved = Snapshot(o);
        var invalid = Reply(r, a, a);
        Assert.Throws<InvalidDataException>(() => o.TryPublish(SparrowGeometry.Reconstruct(r, invalid)));
        Assert.Equal("rejected", e.Accept(r, invalid));
        Assert.Equal("malformed", e.Accept(r, invalid with { Target = 3 }));
        Assert.Equal("expired", e.Accept(r, invalid with { Expired = true }));
        await e.RunAsync();
        Assert.Equal(2, e.Metrics.Attempts);
        Assert.Equal(2, e.Metrics.Rejections);
        Assert.Equal(saved, Snapshot(o));
        Assert.Equal(1, Validator.Check(p, saved, Clock()));
    }

    [Fact]
    public void PublicationFailureIsDistinctAndPreservesSnapshot()
    {
        var dir = Directory.CreateTempSubdirectory();
        string path = Path.Combine(dir.FullName, "live", "layout.json");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        try
        {
            var (_, o, r, e) = Setup(SparrowProcess.Local(), Clock(), path);
            var saved = Snapshot(o);
            Directory.Move(Path.GetDirectoryName(path)!, Path.Combine(dir.FullName, "saved"));
            var a = r.Poses[0];
            Assert.Equal("publication_failed", e.Accept(r, Reply(r, a, a with { X = 1 })));
            Assert.Equal(saved, Snapshot(o));
            Assert.Equal(saved, File.ReadAllBytes(Path.Combine(dir.FullName, "saved", "layout.json")));
        }
        finally { dir.Delete(true); }
    }

    [Theory]
    [InlineData("sys.exit(13)", "worker_failed")]
    [InlineData("print('not json')", "malformed")]
    [InlineData("print('{}')", "malformed")]
    [InlineData("sys.stdout.write('partial')", "malformed")]
    [InlineData("sys.stderr.buffer.write(b'x'*1000000);sys.stdout.buffer.write(b'x'*9000000)", "malformed")]
    public async Task A22_A26_WorkerErrorsPreserveIncumbent(string code, string outcome)
    {
        var (_, o, _, e) = Setup(Script(code), Clock());
        var old = Snapshot(o);
        await e.RunAsync();
        Assert.Equal(outcome, e.Metrics.Status);
        Assert.Equal(1, e.Metrics.Reaped);
        Assert.Equal(old, Snapshot(o));
        log.WriteLine($"{outcome} elapsed_ms={e.Metrics.WorkerMs:F3}");
    }

    public static IEnumerable<object[]> ShutdownCases()
    {
        foreach (string mode in new[] { "late", "hung", "saturated", "cancelled" })
            yield return new object[] { mode, false };
        if (Environment.GetEnvironmentVariable("NESTING_E0_FULL_TIMING") == "1")
        {
            yield return new object[] { "hung", true };
            yield return new object[] { "saturated", true };
        }
    }

    [Theory]
    [MemberData(nameof(ShutdownCases))]
    public async Task A21_A23_A26_BoundedShutdownAndNoLatePublication(string mode, bool full)
    {
        var (_, o, r, e) = Setup(SparrowProcess.Local(), Clock());
        var old = Snapshot(o);
        var a = r.Poses[0];
        string code = mode switch
        {
            "late" => "sys.stdin.buffer.read();" + Print(Reply(r, a, a with { X = 1 })),
            "saturated" => "exec('while True:\\n sys.stdout.buffer.write(bytes(65536))\\n sys.stderr.buffer.write(bytes(65536))\\n time.sleep(0.002)')",
            "hung" => "subprocess.Popen([sys.executable,'-B','-c','import time;time.sleep(75)']);time.sleep(75)",
            _ => "time.sleep(15)"
        };
        using var cts = new CancellationTokenSource();
        if (mode == "cancelled") cts.CancelAfter(400);
        int budget = full ? 60 : 3;
        var end = Clock(budget);
        var coop = end.Within(TimeSpan.FromMilliseconds(full ? 55000 : 600));
        var hard = end.Within(TimeSpan.FromMilliseconds(full ? 57000 : 1100));
        var (status, reply) = await Script(code).SeparateAsync(r, coop, hard, e.Metrics, cts.Token);
        Assert.Null(reply);
        Assert.Equal(mode == "cancelled" ? "cancelled" : "expired", status);
        Assert.Equal(mode == "late" ? 0 : 1, e.Metrics.Forced);
        Assert.Equal(1, e.Metrics.Reaped);
        Assert.True(end.Remaining > TimeSpan.Zero);
        Assert.Equal(old, Snapshot(o));
        log.WriteLine($"{mode} full={full} elapsed_ms={budget*1000 - end.Remaining.TotalMilliseconds:F3} shutdown_ms={e.Metrics.ShutdownMs:F3} forced={e.Metrics.Forced} reaped={e.Metrics.Reaped}");
    }

    [Fact]
    public async Task A23_NoNewWorkOrValidationInsideReserve()
    {
        var (_, o, r, e) = Setup(new(() => throw new InvalidOperationException()), Clock(0.7));
        var a = r.Poses[0];
        Assert.Equal("expired", e.Accept(r, Reply(r, a, a with { X = 1 })));
        await e.RunAsync();
        Assert.Equal(0, e.Metrics.Attempts);
        Assert.Equal(0, e.Metrics.ValidationMs);
        Assert.Equal(1, o.Count);
    }

    [Fact]
    public async Task OversizedRequestNeverStartsWorker()
    {
        var (_, _, r, e) = Setup(SparrowProcess.Local(), Clock());
        var worker = new SparrowProcess(() => throw new InvalidOperationException());
        var huge = r with { Poses = Enumerable.Repeat(r.Poses[0], 170000).ToArray() };
        var result = await worker.SeparateAsync(huge, Clock(), Clock(), e.Metrics, default);
        Assert.Equal("oversize_request", result.Status);
    }
}
