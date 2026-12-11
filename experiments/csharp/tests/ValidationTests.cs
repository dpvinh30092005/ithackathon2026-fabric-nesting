using System.Text;
using System.Text.Json;
using Xunit;

namespace Nesting.Tests;

public class ValidationTests
{
    static Deadline Budget() => new(TimeSpan.FromSeconds(100));
    static readonly Problem Disk = GeometryTests.Read("""{"id":"c","quantity":1,"radius":1}""");
    static Placement Circle(int id, double x) => new(0, id, new(x, 5), 0);
    static byte[] Bytes(params Placement[] poses) => Output.Serialize(Disk, poses, Budget());
    [Theory]
    [InlineData(2.999998, false)]
    [InlineData(2.9999995, true)]
    [InlineData(3, true)]
    public void EuclideanThreshold(double distance, bool valid)
    {
        var bytes = Bytes(Circle(1, 2), Circle(2, 2 + distance));
        if (valid) Assert.Equal(2, Validator.Check(Disk, bytes, Budget()));
        else Assert.Throws<InvalidDataException>(() => Validator.Check(Disk, bytes, Budget()));
    }
    [Fact]
    public void CompleteSetsHaveNoPlacementCap()
    {
        var bytes = Bytes(Enumerable.Range(0, 401).Select(i => Circle(i, 2 + 4 * i)).ToArray());
        Assert.Equal(401, Validator.Check(Disk, bytes, Budget()));
    }

    [Theory]
    [InlineData("""{"set_id":1,"piece_id":"unknown","center":[2,3]}""")]
    [InlineData("""{"set_id":1,"piece_id":"c","center":[0,3]}""")]
    [InlineData("""{"set_id":1,"piece_id":"c","center":[2,3],"vertices":[]}""")]
    [InlineData("""{"set_id":1.5,"piece_id":"c","center":[2,3]}""")]
    public void RejectsBadPlacement(string entry) =>
        Assert.Throws<InvalidDataException>(() => Validator.Check(Disk, Encoding.UTF8.GetBytes("{\"placements\":[" + entry + "]}"), Budget()));

    [Fact]
    public void ConcavePocketAndContainment()
    {
        var p = GeometryTests.Read("""{"id":"L","quantity":1,"vertices":[[0,0],[10,0],[10,2],[2,2],[2,10],[0,10]]},{"id":"c","quantity":1,"radius":1}""");
        Placement poly = new(0, 1, new(100, 200), 0);
        void Validate(Point center) => Validator.Check(p, Output.Serialize(p, [poly, new(1, 1, center, 0)], Budget()), Budget());
        Validate(new(105, 205));
        Assert.Throws<InvalidDataException>(() => Validate(new(101, 205)));
        Assert.Throws<InvalidDataException>(() => Validator.Check(p, Output.Serialize(p, [poly], Budget()), Budget()));
    }

    [Fact]
    public void RigidFitFromSubmittedBytes()
    {
        var p = GeometryTests.Read("""{"id":"p","quantity":1,"vertices":[[1000000000,1000000000],[1000000020,1000000000],[1000000002,1000000007]]}""");
        var bytes = Output.Serialize(p, [new(0, 1, new(100, 200), Math.PI * 17 / 180)], Budget());
        Assert.Equal(1, Validator.Check(p, bytes, Budget()));
        foreach (var ring in new[] { "[[20,0],[0,0],[18,7]]", "[[0,0],[40,0],[4,14]]", "[[0,0],[20,0]]" })
            Assert.Throws<InvalidDataException>(() => Validator.Check(p, Encoding.UTF8.GetBytes(
                "{\"placements\":[{\"set_id\":0,\"piece_id\":\"p\",\"vertices\":" + ring + "}]}"), Budget()));
    }

    [Fact]
    public void RejectsCrossingAndNestedPolygonsAndAcceptsSeparatedEdges()
    {
        var problem = GeometryTests.Read("""{"id":"a","quantity":1,"vertices":[[0,0],[10,0],[10,2],[0,2]]},{"id":"b","quantity":1,"vertices":[[0,0],[1,0],[1,1],[0,1]]}""");
        Placement first = new(0, 1, new(100, 100), 0);
        void Check(double y) => Validator.Check(problem, Output.Serialize(problem, [first, new(1, 1, new(104, y), 0)], Budget()), Budget());
        Assert.Throws<InvalidDataException>(() => Check(100.5));
        Assert.Throws<InvalidDataException>(() => Check(101.5));
        Assert.Throws<InvalidDataException>(() => Check(102.999998));
        Check(103);
    }

    [Fact]
    public void FailedStagingAndExpiredValidationKeepSnapshot()
    {
        var clock = new TickingClock();
        var deadline = new Deadline(TimeSpan.FromSeconds(2), clock);
        var root = Directory.CreateTempSubdirectory();
        string dir = Path.Combine(root.FullName, "live"), saved = Path.Combine(root.FullName, "saved");
        Directory.CreateDirectory(dir);
        try
        {
            var output = new Output(Disk, deadline, Path.Combine(dir, "out.json"));
            output.TryPublish([Circle(0, 2)]);
            Directory.Move(dir, saved);
            Assert.Throws<DirectoryNotFoundException>(() => output.TryPublish([Circle(0, 2), Circle(1, 6)]));
            Directory.Move(saved, dir);
            var poses = Enumerable.Range(0, 30).Select(i => Circle(i, 2 + 4 * i)).ToArray();
            // Two checks before serialization, then one per pose. Expire during validation.
            clock.TicksLeft = 40;
            Assert.Throws<OperationCanceledException>(() => output.TryPublish(poses));
            using var memory = new MemoryStream();
            output.WriteTo(memory);
            Assert.Equal(1, output.Count);
            Assert.Equal(memory.ToArray(), File.ReadAllBytes(Path.Combine(dir, "out.json")));
        }
        finally { root.Delete(true); }
    }

    sealed class TickingClock : TimeProvider
    {
        public int TicksLeft = int.MaxValue;
        public override long GetTimestamp() => --TicksLeft <= 0 ? 3 * TimestampFrequency : 0;
    }

    [Fact]
    public void GridAgreesWithAllPairs()
    {
        var rng = new Random(1500);
        for (int trial = 0; trial < 30; trial++)
        {
            var poses = Enumerable.Range(0, 90).Select(i => new Placement(0, i, new(1 + rng.NextDouble() * 260, 1 + rng.NextDouble() * 250), 0)).ToArray();
            var bytes = Bytes(poses);
            bool oracle = poses.SelectMany((p, i) => poses.Skip(i + 1).Select(q => double.Hypot(p.Anchor.X - q.Anchor.X, p.Anchor.Y - q.Anchor.Y))).All(d => d >= 3 - Problem.Epsilon);
            Assert.Equal(oracle, Record.Exception(() => Validator.Check(Disk, bytes, Budget())) == null);
        }
    }

    [Fact]
    public void CheckpointSurvivesRejectionCancellationAndCompetingWriters()
    {
        var directory = Directory.CreateTempSubdirectory();
        try
        {
            string path = Path.Combine(directory.FullName, "layout.json");
            var output = new Output(Disk, Budget(), path);
            Assert.True(output.TryPublish([Circle(1, 3)]));
            var old = File.ReadAllBytes(path);
            Assert.Throws<InvalidDataException>(() => output.TryPublish([Circle(1, 3), Circle(2, 3)]));
            Assert.Throws<OperationCanceledException>(() => output.TryPublish([Circle(1, 3), Circle(2, 9)], new CancellationToken(true)));
            if (OperatingSystem.IsWindows())
            {
                using var held = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.Read);
                var failure = Record.Exception(() => output.TryPublish([Circle(1, 3), Circle(2, 9)]));
                Assert.True(failure is IOException or UnauthorizedAccessException, failure?.ToString());
            }
            Assert.Equal(old, File.ReadAllBytes(path));
            Assert.Equal(1, output.Count);
            Parallel.For(2, 10, n => output.TryPublish(Enumerable.Range(0, n).Select(i => Circle(i, 3 + 4 * i))));
            Assert.Equal(9, Validator.Check(Disk, File.ReadAllBytes(path), Budget()));
            Assert.Single(directory.GetFiles());
        }
        finally { directory.Delete(true); }
    }
}
