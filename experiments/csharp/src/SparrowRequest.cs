namespace Nesting;

internal sealed record SparrowRequest(double Width, double Height, int Target, int[] Quantities,
    int[] Demand, double[][][] Vertices, double[] Radii, SparrowPose[] Poses, uint Seed, int Workers, long BudgetMs);
