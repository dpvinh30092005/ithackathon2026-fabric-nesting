using System.Diagnostics;
using System.Text;
using Xunit;

namespace Nesting.Tests;

public class SearchTests
{
    static (Problem Problem, Deadline Deadline, Output Output, RepairSpace Space) Setup(int length, int quantity)
    {
        var bytes=Encoding.UTF8.GetBytes($$"""{"L":{{length}},"W":5,"pieces":[{"id":"r","quantity":{{quantity}},"vertices":[[0,0],[5,0],[5,5],[0,5]]}]}""");
        var p=Problem.Parse(bytes);
        var d=new Deadline(TimeSpan.FromSeconds(5));
        var output=new Output(p,d);
        var c=new Construction(p,output,d,Stopwatch.StartNew(),1);
        var poses=Enumerable.Range(0,quantity).Select(i=>new Placement(0,1,new Point(6*i,0),0)).ToArray();
        Assert.True(output.TryPublish(poses));
        poses[0]=default;
        Assert.Equal(1,output.Best.Poses[0].SetId);
        return (p,d,output,new RepairSpace(p,c));
    }

    [Fact]
    public void RemovalInvalidatesGridAndRegionsAndRestoresExactSlots()
    {
        var s=Setup(23,2);
        var original=new SearchState(s.Space,s.Output.Best,s.Deadline,default,new WorkStats());
        var state=original.Clone();
        var before=state.Probe(2,false)!;
        Assert.True(before.Shape.Bounds.Left>10);
        Assert.NotNull(state.Probe(2,false,before));
        Assert.Equal(2,state.Missing(0));
        var removed=state.Remove(0);
        Assert.Equal(3,state.Missing(0));
        Assert.Equal(0,state.Probe(2,false)!.Shape.Bounds.Left);
        Assert.True(state.Restore(0,removed));
        Assert.False(state.Restore(0,removed));
        Assert.False(state.Move(0,removed with {Anchor=new(6,0)}));
        Assert.Equal(removed,state[0]);
        Assert.True(state.Move(0,removed with {Anchor=new(18,0)}));
        Assert.Equal(0,state.Probe(2,false)!.Shape.Bounds.Left);
        Assert.True(state.Insert(2,state.Probe(2,false)!));
        Assert.Equal(1,state.Missing(0));
        Assert.Equal(2,original.Missing(0));
        Assert.Equal(removed,original[0]);
    }

    [Fact]
    public void CancelledMovesAndSearchLeaveValidatedIncumbentIntact()
    {
        var s=Setup(11,1);
        using var cts=new CancellationTokenSource();
        var state=new SearchState(s.Space,s.Output.Best,s.Deadline,cts.Token,new WorkStats());
        var incumbent=s.Output.Best;
        cts.Cancel();
        Assert.Throws<OperationCanceledException>(()=>state.Move(0,incumbent.Poses[0] with {Anchor=new(6,0)}));
        Assert.Equal(incumbent.Poses[0],state[0]);
        new Alns(s.Space,s.Output,s.Deadline,Stopwatch.StartNew(),1,1,cts.Token).Run();
        Assert.Same(incumbent,s.Output.Best);
    }

    [Fact]
    public void CompleteRepairPublishesOnlyAfterValidationAndKeepsOldSnapshot()
    {
        var s=Setup(11,1);
        var old=s.Output.Best;
        new Alns(s.Space,s.Output,s.Deadline,Stopwatch.StartNew(),1,1,default).Run();
        Assert.Single(old.Poses);
        Assert.Equal(2,s.Output.Count);
        using var stream=new MemoryStream();
        s.Output.WriteTo(stream);
        Assert.Equal(2,Validator.Check(s.Problem,stream.ToArray(),s.Deadline));
    }

    [Fact]
    public void BlockerIdsSurviveRebuildAndAppend()
    {
        var s=Setup(23,2);
        var state=new SearchState(s.Space,s.Output.Best,s.Deadline,default,new WorkStats());
        var first=state.Remove(0);
        var probe=Blf.FromPose(s.Space.Bank(0)[0],first with {Anchor=new(6,0)});
        Assert.Equal(new[]{1},state.Blockers(probe));
        Assert.True(state.Restore(0,first));
        Assert.Equal(new[]{0},state.Blockers(Blf.FromPose(s.Space.Bank(0)[0],first)));
    }

    [Fact]
    public void EarlierPhaseCancellationDoesNotPoisonSharedNfp()
    {
        var s=Setup(23,2);
        var r=s.Space.Bank(0)[0];
        using var cts=new CancellationTokenSource();
        cts.Cancel();
        Assert.Throws<OperationCanceledException>(()=>s.Space.Cache.Get(r,r,s.Deadline,cts.Token));
        Assert.NotEmpty(s.Space.Cache.Get(r,r,s.Deadline,default));
    }

    [Fact]
    public void AdaptiveRepairReachesCertifiedBoundAndExtraRotationsHaveStableIds()
    {
        var s=Setup(11,1);
        var angles=s.Space.Refined(0);
        Assert.Equal(4,angles.Select(r=>r.Id).Distinct().Count());
        Assert.All(angles,r=>Assert.Same(r,s.Space.Resolve(r.Pose(default,1))));
        var search=new Alns(s.Space,s.Output,s.Deadline,Stopwatch.StartNew(),1,1,default);
        search.Run(adaptive:true);
        Assert.Equal(s.Problem.UpperBound,(long?)s.Output.Count);
        Assert.Contains("gain_n=1",search.Metrics(0));
    }

    [Fact]
    public void ExactVectorContactRecoversCircleGapExcludedByProxy()
    {
        var problem=Problem.Parse(Encoding.UTF8.GetBytes("""{"L":8,"W":2,"pieces":[{"id":"c","quantity":1,"radius":1}]}"""));
        var deadline=new Deadline(TimeSpan.FromSeconds(5));
        var output=new Output(problem,deadline);
        Assert.True(output.TryPublish([new(0,1,new(1,1),0),new(0,2,new(7,1),0)]));
        var c=new Construction(problem,output,deadline,Stopwatch.StartNew(),1);
        var state=new SearchState(new RepairSpace(problem,c),output.Best,deadline,default,new WorkStats());
        Assert.Null(state.Probe(2,false));
        var contact=state.Contact(2,new Random(1));
        Assert.NotNull(contact);
        Assert.True(state.Insert(2,contact!));
        Assert.True(output.TryPublish(state.Placed));
        Assert.Equal(3,output.Count);
    }

    [Theory]
    [InlineData(0,0)]
    [InlineData(0,1)]
    [InlineData(1,0)]
    public void VectorContactSupportsObliqueFacesAndAnalyticCircles(int fixedType, int movingType)
    {
        var problem=Problem.Parse(Encoding.UTF8.GetBytes("""{"L":100,"W":100,"pieces":[{"id":"p","quantity":1,"vertices":[[0,0],[8,0],[8,4],[0,4]]},{"id":"c","quantity":1,"radius":2}]}"""));
        var deadline=new Deadline(TimeSpan.FromSeconds(5));
        var fixedShape=new Rotation(problem.Types[fixedType],fixedType,0.37,0).At(new(30,30));
        var moving=new Rotation(problem.Types[movingType],movingType,0.81,1);
        Assert.Contains(VectorContacts.Translations(fixedShape,moving.At(default),3),
            lower=>!Validator.TooClose(fixedShape,moving.At(lower),deadline,default));
    }

    [Fact]
    public void ExactCandidateKeepsItsSubgridTranslation()
    {
        var s=Setup(23,1);
        var state=new SearchState(s.Space,s.Output.Best,s.Deadline,default,new WorkStats());
        var r=s.Space.Bank(0)[0];
        var pose=r.Pose(new(6.00001234,0),2);
        Assert.True(state.Insert(1,Blf.FromPose(r,pose)));
        Assert.Equal(pose,state[1]);
    }

    [Fact]
    public void MixedWorkersAdvanceTwiceFromOneSet()
    {
        var s=Setup(18,1);
        var search=new Alns(s.Space,s.Output,s.Deadline,Stopwatch.StartNew(),2,1,default);
        search.Run(adaptive:true,mixed:true);
        Assert.Equal(3,s.Output.Count);
        Assert.Contains("gain_n=2",search.Metrics(0));
    }
}
