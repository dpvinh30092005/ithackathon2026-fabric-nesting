using System.Globalization;
using System.Collections.Immutable;
using System.Text.Json;

namespace Nesting;

internal readonly record struct Placement(int Type, int SetId, Point Anchor, double Angle);
internal sealed record Incumbent(ImmutableArray<Placement> Poses, int Count, double UsedLength);

internal sealed class Output
{
    private sealed record Snapshot(byte[] Bytes, Incumbent Layout);
    private readonly object gate = new();
    private readonly Problem problem;
    private readonly Deadline deadline;
    private readonly string? path;
    private Snapshot current = new([], new([], -1, double.PositiveInfinity));
    public Incumbent Best => Volatile.Read(ref current).Layout;
    public int Count => Best.Count;

    public Output(Problem problem, Deadline deadline, string? path = null)
    {
        this.problem = problem;
        this.deadline = deadline;
        this.path = path == null ? null : Path.GetFullPath(path);
        TryPublish([]);
    }

    internal static byte[] Serialize(Problem problem, IEnumerable<Placement> poses, Deadline deadline, CancellationToken token = default)
    {
        using var stream = new MemoryStream();
        using var writer = new Utf8JsonWriter(stream);
        void WritePoint(Point p)
        {
            if (!double.IsFinite(p.X) || !double.IsFinite(p.Y)) throw new InvalidDataException("Nonfinite placement.");
            writer.WriteStartArray();
            writer.WriteRawValue(p.X.ToString("F12", CultureInfo.InvariantCulture), skipInputValidation: true);
            writer.WriteRawValue(p.Y.ToString("F12", CultureInfo.InvariantCulture), skipInputValidation: true);
            writer.WriteEndArray();
        }
        writer.WriteStartObject(); writer.WriteStartArray("placements");
        foreach (var pose in poses)
        {
            deadline.Check(token);
            var piece = problem.Types[pose.Type];
            writer.WriteStartObject();
            writer.WriteNumber("set_id", pose.SetId); writer.WriteString("piece_id", piece.Id);
            if (piece.IsCircle)
            {
                writer.WritePropertyName("center"); WritePoint(pose.Anchor);
            }
            else
            {
                writer.WriteStartArray("vertices");
                foreach (var p in piece.Place(pose.Anchor, pose.Angle)) WritePoint(p);
                writer.WriteEndArray();
            }
            writer.WriteEndObject();
        }
        writer.WriteEndArray(); writer.WriteEndObject(); writer.Flush();
        return stream.ToArray();
    }

    public bool TryPublish(IEnumerable<Placement> candidate, CancellationToken token = default, double usedLength = double.PositiveInfinity)
    {
        deadline.Check(token);
        var poses = candidate.ToImmutableArray();
        var bytes = Serialize(problem, poses, deadline, token);
        var layout = new Incumbent(poses, Validator.Check(problem, bytes, deadline, token), usedLength);
        var snapshot = new Snapshot(bytes, layout);
        lock (gate)
        {
            deadline.Check(token);
            if (layout.Count < current.Layout.Count || layout.Count == current.Layout.Count && !(usedLength < current.Layout.UsedLength)) return false;
            if (path != null) Replace(bytes, token);
            Volatile.Write(ref current, snapshot);
            return true;
        }
    }

    private void Replace(byte[] bytes, CancellationToken token)
    {
        string temp = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
        var file = new FileStream(temp, FileMode.CreateNew, FileAccess.Write, FileShare.None);
        try
        {
            using (file)
            {
                file.Write(bytes);
                file.Flush(flushToDisk: true);
            }
            // Byte identity ensures the staged file is precisely the validated snapshot.
            if (!File.ReadAllBytes(temp).AsSpan().SequenceEqual(bytes)) throw new IOException("Staged checkpoint mismatch.");
            deadline.Check(token);
            File.Move(temp, path!, overwrite: true);
        }
        catch
        {
            File.Delete(temp);
            throw;
        }
    }

    public void WriteTo(Stream stream) => stream.Write(Volatile.Read(ref current).Bytes);
}
