using System.Text.Json.Serialization;

namespace Nesting;

// Competition frame. Polygon anchor = original vertex zero, disk anchor = center.
internal sealed record SparrowPose(
    [property: JsonRequired] int Kind, [property: JsonRequired] double X,
    [property: JsonRequired] double Y, [property: JsonRequired] double Radians,
    [property: JsonRequired] bool Reflected);
