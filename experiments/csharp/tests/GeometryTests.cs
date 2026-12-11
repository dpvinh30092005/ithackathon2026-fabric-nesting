using System.IO.Compression;
using System.Security.Cryptography;
using Xunit;

namespace Nesting.Tests;

public class GeometryTests
{
    internal static Problem Read(string pieces) => Problem.Parse(System.Text.Encoding.UTF8.GetBytes(
        "{\"L\":6000,\"W\":1500,\"pieces\":[" + pieces + "]}"));

    [Fact]
    public void LargeOriginRotationPreservesAreaAndOrder()
    {
        var piece = Read("""{"id":"p","quantity":1,"vertices":[[1000000000,1000000000],[1000000020,1000000000],[1000000002,1000000007]]}""").Types[0];
        Assert.Equal(70, piece.Area);
        var angle = 17 * Math.PI / 180;
        var points = piece.Place(new Point(30, 40), angle);
        Assert.Equal(new Point(30, 40), points[0]);
        Assert.Equal(30 + 20 * Math.Cos(angle), points[1].X, 12);
        Assert.Equal(40 + 2 * Math.Sin(angle) + 7 * Math.Cos(angle), points[2].Y, 12);
        Assert.Equal(1000000000, piece.Original[0].X);
    }

    [Fact]
    public void ExactFitAndConservativeBound()
    {
        var problem = Read("""{"id":"sheet","quantity":1,"vertices":[[0,0],[6000,0],[6000,1500],[0,1500]]}""");
        Assert.True(problem.Sheet.Contains(Box.Of(problem.Types[0].Place(default, 0))));
        Assert.Equal(1L, problem.UpperBound);
        Assert.False(problem.Sheet.Contains(Box.Of(problem.Types[0].Place(new(0.1, 0), 0))));
    }

    [Fact]
    public void ConcaveCollinearAndCircle()
    {
        var p = Read("""{"id":"L","quantity":2,"vertices":[[0,0],[2,0],[4,0],[4,1],[1,1],[1,4],[0,4]]},{"id":"c","quantity":3,"radius":2}""");
        Assert.Equal(1, p.Index["c"]);
        Assert.Equal(14 + 12 * Math.PI, p.SetArea, 12);
        Assert.True(p.Sheet.Contains(Box.Circle(new(2, 2), 2)));
        Assert.False(p.Sheet.Contains(Box.Circle(new(1, 2), 2)));
    }

    [Theory]
    [InlineData("""{"id":"a","radius":1,"quantity":0}""")]
    [InlineData("""{"id":"a","radius":0,"quantity":1}""")]
    [InlineData("""{"id":"a","radius":1,"quantity":1},{"id":"a","radius":2,"quantity":1}""")]
    [InlineData("""{"id":"a","quantity":1,"radius":1,"vertices":[]}""")]
    [InlineData("""{"id":"a","quantity":1,"vertices":[[0,0],[1,0],[0,0]]}""")]
    [InlineData("""{"id":"a","quantity":1,"vertices":[[0,0],[4,0],[0,3],[3,3]]}""")]
    public void RejectsMalformedShapes(string pieces) => Assert.Throws<InvalidDataException>(() => Read(pieces));

    [Fact]
    public void AcceptsIntegralMeasurementsFromJsonWriters()
    {
        var p=Problem.Parse("""{"L":6e3,"W":1500.0,"pieces":[{"id":"disk","quantity":2,"radius":2.0}]}"""u8.ToArray());
        Assert.Equal(8*Math.PI,p.SetArea);
    }

    [Fact]
    public void DeadlineIncludesPriorWork()
    {
        var clock = new ManualClock();
        var deadline = new Deadline(TimeSpan.FromSeconds(1), clock);
        clock.Now = TimeSpan.TicksPerSecond;
        Assert.Throws<OperationCanceledException>(() => deadline.Check());
    }

    sealed class ManualClock : TimeProvider
    {
        public long Now;
        public override long TimestampFrequency => TimeSpan.TicksPerSecond;
        public override long GetTimestamp() => Now;
    }

    [Fact]
    public void PinnedSuiteParsesWithVerifiedHashes()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null && !File.Exists(Path.Combine(dir.FullName, "runs/audit-fd5ae264.zip"))) dir = dir.Parent;
        var archive = Environment.GetEnvironmentVariable("NEST_AUDIT_ZIP") ??
            Path.Combine(dir?.FullName ?? ".", "runs/audit-fd5ae264.zip");
        using var zip = ZipFile.OpenRead(archive);
        byte[] Bytes(string name)
        {
            using var stream = zip.GetEntry(name)!.Open();
            using var copy = new MemoryStream();
            stream.CopyTo(copy);
            return copy.ToArray();
        }
        var manifest = Bytes("manifest.csv");
        Assert.Equal("AD45082ED1E565DFB7F5CBCDDEFC87C8DA218F933E10160A017A680DF0B3B724", Convert.ToHexString(SHA256.HashData(manifest)));
        var rows = System.Text.Encoding.UTF8.GetString(manifest).Trim().Split('\n').Skip(1).ToArray();
        Assert.Equal(30, rows.Length);
        foreach (var row in rows)
        {
            var fields = row.Trim().Split(',');
            var bytes = Bytes("dataset/train/" + fields[0]);
            Assert.Equal(fields[1].ToUpperInvariant(), Convert.ToHexString(SHA256.HashData(bytes)));
            var p = Problem.Parse(bytes);
            Assert.True(p.SetArea > 0 && p.UpperBound >= 1);
        }
    }
}
