namespace Nesting;

internal static class SparrowGeometry
{
    internal static SparrowRequest Request(Problem problem, Incumbent parent, uint seed, long budgetMs)
    {
        int target = checked(parent.Count + 1);
        var quantities = problem.Types.Select(p => p.Quantity).ToArray();
        return new(problem.Sheet.Right, problem.Sheet.Top, target, quantities,
            quantities.Select(q => checked(target * q)).ToArray(),
            problem.Types.Select(p => p.Local.Select(v => new[] { v.X, v.Y }).ToArray()).ToArray(),
            problem.Types.Select(p => p.Radius).ToArray(),
            parent.Poses.Select(p => new SparrowPose(p.Type, p.Anchor.X, p.Anchor.Y, p.Angle, false)).ToArray(),
            seed, 2, budgetMs);
    }

    internal static Placement[] Reconstruct(SparrowRequest request, SparrowResponse response)
    {
        if (response.Target != request.Target || response.RawWidth != request.Width + 2 ||
            response.RawHeight != request.Height + 2 || response.Poses == null ||
            response.Poses.Length != request.Demand.Sum() || response.Iterations < 0 || response.Moves < 0 ||
            response.Evaluations < 0 || response.ElapsedMs < 0 || !(response.InitialLoss >= 0) ||
            !(response.Loss >= 0) || !double.IsFinite(response.Loss) || !double.IsFinite(response.InitialLoss))
            throw new InvalidDataException("Unexpected Sparrow response header or quantity.");

        var counts = new int[request.Demand.Length];
        var result = new Placement[response.Poses.Length];
        for (int i = 0; i < result.Length; i++)
        {
            var pose = response.Poses[i];
            if (pose == null || (uint)pose.Kind >= counts.Length || pose.Reflected ||
                !double.IsFinite(pose.X) || !double.IsFinite(pose.Y) || !double.IsFinite(pose.Radians) ||
                counts[pose.Kind] >= request.Demand[pose.Kind])
                throw new InvalidDataException("Invalid external occurrence or transform.");
            // Identical copies can be regrouped. Upstream keys change on remove/reinsert.
            int set = 1 + counts[pose.Kind]++ / request.Quantities[pose.Kind];
            result[i] = new(pose.Kind, set, new(pose.X, pose.Y), pose.Radians);
        }
        if (!counts.SequenceEqual(request.Demand)) throw new InvalidDataException("Missing occurrences.");
        return result;
    }
}
