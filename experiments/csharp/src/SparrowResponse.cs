using System.Text.Json.Serialization;

namespace Nesting;

internal sealed record SparrowResponse(
    [property: JsonRequired] int Target, [property: JsonRequired] SparrowPose[] Poses,
    [property: JsonRequired] double RawWidth, [property: JsonRequired] double RawHeight,
    [property: JsonRequired] double InitialLoss, [property: JsonRequired] double Loss,
    [property: JsonRequired] long Iterations, [property: JsonRequired] long Moves,
    [property: JsonRequired] long Evaluations, [property: JsonRequired] long ElapsedMs,
    [property: JsonRequired] bool Expired);
