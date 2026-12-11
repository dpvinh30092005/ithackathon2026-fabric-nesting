using System.Diagnostics;
using System.Text;
using Clipper2Lib;
using Xunit;

namespace Nesting.Tests;

public class ConstructionTests
{
    static Problem Read(int l,int w,string pieces)=>Problem.Parse(Encoding.UTF8.GetBytes(
        $"{{\"L\":{l},\"W\":{w},\"pieces\":[{pieces}]}}"));

    static int Solve(Problem problem,bool safeOnly=false)
    {
        var time=new Deadline(TimeSpan.FromSeconds(10));
        var output=new Output(problem,time);
        var solver=new Construction(problem,output,time,Stopwatch.StartNew(),1);
        solver.Run(safeOnly);
        using var bytes=new MemoryStream();
        output.WriteTo(bytes);
        return Validator.Check(problem,bytes.ToArray(),time);
    }

    [Theory]
    [InlineData("""{"id":"p","quantity":1,"vertices":[[0,0],[10,0],[10,5],[0,5]]}""")]
    [InlineData("""{"id":"p","quantity":1,"vertices":[[0,0],[8,6],[5,10],[-3,4]]}""")]
    public void ExactFitWithZeroOrNonCardinalRotation(string piece)
    {
        var p=Read(10,5,piece);
        Assert.Equal(1,Solve(p,true));
        Assert.Equal(0,50-p.SetArea);
    }

    [Fact]
    public void ExactOneMillimetreAlongDegenerateLine()
    {
        Assert.Equal(1,Solve(Read(5,2,"""{"id":"disk","radius":1,"quantity":2}""")));
        Assert.Equal(1,Solve(Read(8,2,"""{"id":"disk","radius":1,"quantity":3}"""),true));
        Assert.Equal(0,Solve(Read(4,2,"""{"id":"disk","radius":1,"quantity":2}""")));
    }

    private const string Pocket="""{"id":"p","quantity":1,"vertices":[[0,0],[100,0],[100,100],[55,100],[55,80],[80,80],[80,20],[20,20],[20,80],[45,80],[45,100],[0,100]]}""";

    [Theory]
    [InlineData("""{"id":"square","quantity":1,"vertices":[[0,0],[30,0],[30,30],[0,30]]}""")]
    [InlineData("""{"id":"disk","radius":15,"quantity":1}""")]
    public void UsesAnEnclosedFreeTranslationRegion(string content)
    {
        var p=Read(100,100,Pocket+","+content);
        Assert.Equal(0,Solve(p,true));
        Assert.Equal(1,Solve(p));
        var a=new Rotation(p.Types[0],0,0,0);
        var b=new Rotation(p.Types[1],1,0,1);
        var nfp=new Nfp();var dl=new Deadline(TimeSpan.FromSeconds(10));
        var rings=nfp.Get(a,b,dl,default);
        Assert.Contains(rings,path=>Clipper.Area(path)<0);
        Assert.Same(rings,nfp.Get(a,b,dl,default));
        nfp.Get(b,a,dl,default);
        Assert.Equal(1,nfp.Builds);
    }

    [Fact]
    public void SafePackingHasNoDemoCap()=>Assert.True(Solve(Read(1300,2,"""{"id":"c","radius":1,"quantity":1}"""),true)>400);

    [Fact]
    public void CancellationKeepsFirstCompleteCheckpoint()
    {
        var p=Read(100,100,"""{"id":"c","quantity":2,"radius":2}""");
        var hard=new Deadline(TimeSpan.FromSeconds(10));
        var output=new Output(p,hard);
        using var cts=new CancellationTokenSource();
        var clock=new CancelClock(()=>{if(output.Count>0) cts.Cancel();});
        var solver=new Construction(p,output,new Deadline(TimeSpan.FromSeconds(5),clock),Stopwatch.StartNew(),1,token:cts.Token);
        solver.Run();
        Assert.True(cts.IsCancellationRequested);
        using var bytes=new MemoryStream();output.WriteTo(bytes);
        Assert.True(Validator.Check(p,bytes.ToArray(),hard)>=1);
    }
    [Fact]
    public void ConvexSumMatchesFilledBoundaryConvolution()
    {
        var p=Read(100,100,Pocket+""",{"id":"angle","quantity":1,"vertices":[[0,0],[20,0],[20,4],[5,4],[5,15],[0,15]]}""");
        var deadline=new Deadline(TimeSpan.FromSeconds(10));
        var a=new Rotation(p.Types[0],0,0,0);
        var b=new Rotation(p.Types[1],1,0,1);
        var reference=Nfp.Build(a.Proxy,b.Proxy,deadline,default);
        var convex=Nfp.BuildFromParts(a.Parts!,b.Parts!,deadline,default);
        Assert.Empty(Clipper.Xor(reference,convex,FillRule.NonZero));
        Rotation[] Family(int t)
        {
            var family=Enumerable.Range(0,4).Select(i=>new Rotation(p.Types[t],t,i*Math.PI/2,t*4+i)).ToArray();
            Rotation.LinkQuarterTurns(family);
            return family;
        }
        var fixedParts=Family(0);var movingParts=Family(1);
        var cache=new Nfp();
        foreach(var f in fixedParts)
        foreach(var m in movingParts)
        {
            var expected=Nfp.BuildFromParts(f.Parts!,m.Parts!,deadline,default);
            Assert.Empty(Clipper.Xor(expected,cache.Get(f,m,deadline,default),FillRule.NonZero));
        }
        Assert.Equal(12,cache.Symmetries);
        // A non-cardinal primary has the same quarter-turn symmetry. Grid
        // rounding before and after rotation may affect a few boundary units.
        var oblique=Enumerable.Range(0,4).Select(i=>new Rotation(p.Types[0],0,0.32+i*Math.PI/2,10+i)).ToArray();
        Rotation.LinkQuarterTurns(oblique);
        var mixed=new Nfp();
        var other=Enumerable.Range(0,4).Select(i=>new Rotation(p.Types[1],1,0.71+i*Math.PI/2,20+i)).ToArray();
        Rotation.LinkQuarterTurns(other);
        foreach(var f in oblique)
        foreach(var m in other)
        {
            var expected=Nfp.BuildFromParts(f.Parts!,m.Parts!,deadline,default);
            var difference=Clipper.Xor(expected,mixed.Get(f,m,deadline,default),FillRule.NonZero);
            Assert.InRange(Math.Abs(Clipper.Area(difference))/(Nfp.Scale*(double)Nfp.Scale),0,0.2);
        }
        Assert.Equal(12,mixed.Symmetries);
    }

    [Fact]
    public void RotatedConvexSumsContainAllPairDifferences()
    {
        var random=new Random(1329);
        for(int i=0;i<50;i++)
        {
            Path64 Ring(int n,double angle)=>new(Enumerable.Range(0,n).Select(j=>
                new Point64(Math.Round(300*Math.Cos(angle+Math.Tau*j/n)),Math.Round(300*Math.Sin(angle+Math.Tau*j/n)))));
            var a=Ring(random.Next(3,19),random.NextDouble());
            var b=Ring(random.Next(3,19),random.NextDouble());
            var hull=ConvexParts.DifferenceHull(a,b);
            Assert.True(Clipper.IsPositive(hull));
            foreach(var x in a)
            foreach(var y in b)
                Assert.NotEqual(PointInPolygonResult.IsOutside,Clipper.PointInPolygon(x-y,hull));
        }
    }
    sealed class CancelClock(Action check):TimeProvider
    {
        public override long GetTimestamp() {check();return Stopwatch.GetTimestamp();}
    }
}
