using System.Diagnostics;
using System.Text;
using Xunit;

namespace Nesting.Tests;

public class FailureDestroyTests
{
    static (RepairSpace Space, SearchState State, Output Output, Deadline End, WorkStats Work)
        Setup(string json, params Placement[] poses)
    {
        var p = Problem.Parse(Encoding.UTF8.GetBytes(json));
        var end = new Deadline(TimeSpan.FromSeconds(10));
        var output = new Output(p,end);
        if (poses.Length > 0) Assert.True(output.TryPublish(poses));
        var space = new RepairSpace(p,new Construction(p,output,end,Stopwatch.StartNew(),1));
        var work = new WorkStats();
        return (space,new SearchState(space,output.Best,end,default,work),output,end,work);
    }

    static (RepairSpace Space, SearchState State, Output Output, Deadline End, WorkStats Work)
        Dense(int width = 2) => Setup($$"""{"L":23,"W":{{width}},"pieces":[{"id":"c","quantity":8,"radius":1}]}""",
            Enumerable.Range(0,8).Select(i => new Placement(0,1,new(1+3*i,1),0)).ToArray());

    static Blf.Item At(RepairSpace space, int type, double x, double y)
    {
        var r = space.Bank(type)[0];
        return Blf.FromPose(r,r.Pose(new(x,y),1));
    }

    static int[] AllPairs(SearchState state, RepairSpace space, Blf.Item item, Deadline end) =>
        state.Slots.Where(i => state[i] is Placement p &&
            Validator.TooClose(item.Shape,Blf.FromPose(space.Resolve(p),p).Shape,end,default)).ToArray();

    [Fact]
    public void ReplayEveryProposalAgainstAnalyticAllPairsAfterRebuild()
    {
        var (space,parent,_,end,work) = Dense();
        var rebuilt = parent.Clone();
        var removed = rebuilt.Remove(2);
        Assert.Equal(new[]{3}, rebuilt.Blockers(At(space,0,9,0)));
        Assert.True(rebuilt.Restore(2,removed));
        Assert.Equal(new[]{2}, rebuilt.Blockers(At(space,0,6,0)));
        int queries = 0, positives = 0;
        var stats = new FailureStats();
        for (int step = 0; step < 32; step++)
        {
            var proposals = FailureDestroy.Proposals(1,1,step);
            var replay = FailureDestroy.Proposals(1,1,step);
            void Audit(Blf.Item item, int[] actual)
            {
                Assert.True(space.Problem.Sheet.Contains(item.Shape.Bounds,1e-9));
                var brute = parent.Slots.Where(i => parent[i] is Placement p &&
                    Math.Abs(p.Anchor.X - item.Shape.Center.X) < 3 - Problem.Epsilon).ToArray();
                Assert.Equal(brute,actual.Order());
                positives += brute.Length;
                queries++;
            }
            var a = FailureDestroy.Generate(parent.Clone(),space,8,2,proposals,end,default,stats,Audit);
            Assert.NotEmpty(a);
            var picked = FailureDestroy.Select(a,FailureDestroy.Selection(1,1,step));
            Assert.Contains(a,x=>x.Victims == picked);
            var b = FailureDestroy.Generate(rebuilt,space,8,2,replay,end,default,new(),Audit);
            Assert.Equal(a.Select(x=>string.Join(',',x.Victims)),b.Select(x=>string.Join(',',x.Victims)));
            Assert.Equal(a.Select(x=>x.Area),b.Select(x=>x.Area));
            Assert.Equal(a.Length,a.Select(x=>string.Join(',',x.Victims)).Distinct().Count());
            Assert.Equal(proposals.Next(),replay.Next());
        }
        Assert.Equal(1024,queries);
        Assert.True(positives >= queries);
        Assert.Equal(512,stats.Poses);
        Assert.Equal(0,work.ClipCalls);
    }

    [Fact]
    public void ConcavePocketBoundaryAndAnalyticCircleDistinguishProxyFromConflict()
    {
        var (space,state,_,end,_) = Setup("""
            {"L":24,"W":12,"pieces":[
            {"id":"u","quantity":1,"vertices":[[0,0],[12,0],[12,12],[9,12],[9,3],[3,3],[3,12],[0,12]]},
            {"id":"c","quantity":1,"radius":1}]}
            """, new(0,1,default,0), new(1,1,new(16,1),0));
        Assert.Empty(state.Blockers(At(space,1,4,4)));
        Assert.Equal(new[]{0},state.Blockers(At(space,1,3.999,4)));
        Assert.Empty(state.Blockers(At(space,1,18,0)));
        Assert.Equal(new[]{1},state.Blockers(At(space,1,17.999,0)));
        Assert.False(state.Restore(3,space.Bank(1)[0].Pose(new(22.001,0),2)));
        Assert.True(state.Restore(3,space.Bank(1)[0].Pose(new(22,0),2)));
        for (int i = 0; i < 16; i++)
            FailureDestroy.Generate(state.Clone(),space,2,3,new(i),end,default,new(),(item,ids) =>
                Assert.Equal(AllPairs(state,space,item,end),ids.Order()));
    }

    [Fact]
    public void EmptyAndOverCapActionsFallBackWithoutConsumingClusterDraw()
    {
        var (space,state,output,end,_) = Setup("""
            {"L":6,"W":2,"pieces":[{"id":"c","quantity":2,"radius":1},
            {"id":"r","quantity":1,"vertices":[[0,0],[6,0],[6,2],[0,2]]}]}
            """);
        Assert.True(state.Restore(0,new(0,1,new(1,1),0)));
        Assert.True(state.Restore(1,new(0,1,new(5,1),0)));
        var stats = new FailureStats();
        var list = FailureDestroy.Generate(state,space,2,2,new(7),end,default,stats);
        Assert.Equal(new[]{0,1},Assert.Single(list).Victims);
        Assert.Equal(0,stats.Feasible);
        var search = new Alns(space,output,end,Stopwatch.StartNew(),1,1,default);
        var actual = new Random(3);
        var baseline = new Random(3);
        Assert.Equal(Alns.Destroy(state,2,0.05,baseline),
            search.ChooseDestroy(state.Clone(),5,2,actual,FailureMode.Ranked,2,0,5,stats,out bool replaced));
        Assert.False(replaced);
        Assert.Equal(1,stats.Fallbacks);
        Assert.Equal(baseline.Next(),actual.Next());
        Assert.Empty(FailureDestroy.Select([],null));
        Assert.Empty(FailureDestroy.Generate(state,space,0,2,new(1),end,default,new()));
    }

    [Fact]
    public void RankChargesDistinctIdsOnceAndUsesCountThenNumericIds()
    {
        var (space,state,_,_,_) = Dense();
        var actions = new List<Candidate>();
        foreach (int[] ids in new int[][] { [], [2,3,4], [3,2,3], [2,3], [2,1] })
            FailureDestroy.AddAction(actions,state,space,ids,2);
        Assert.Equal(2,actions.Count);
        Assert.All(actions,a=>Assert.Equal(2*Math.PI,a.Area));
        Assert.Equal(new[]{1,2},FailureDestroy.Select(actions.ToArray(),null));
        Candidate[] list = [new([1],8),new([0,2],7),new([10],7),new([3],7)];
        Assert.Equal(new[]{3},FailureDestroy.Select(list,null));
        Assert.Equal(new[]{0,2},FailureDestroy.Select(list[..2],null));
        for (int i=0; i<32; i++)
            Assert.Same(list[new Random(i).Next(list.Length)].Victims,FailureDestroy.Select(list,new(i)));
    }

    [Fact]
    public void QuantitiesReconcileAfterClonedDestructionAndBestFit()
    {
        var (space,parent,output,_,_) = Setup("""
            {"L":100,"W":10,"pieces":[{"id":"c","quantity":2,"radius":1},
            {"id":"r","quantity":1,"vertices":[[0,0],[5,0],[5,5],[0,5]]}]}
            """,new(0,1,new(1,1),0),new(0,1,new(5,1),0),new(1,1,new(9,0),0));
        var child = parent.Clone();
        var actions = new List<Candidate>();
        FailureDestroy.AddAction(actions,child,space,[2,1,1],2);
        foreach (int i in FailureDestroy.Select(actions.ToArray(),null)) child.Remove(i);
        Assert.Equal((3,2),(child.Missing(0),child.Missing(1)));
        foreach (int i in child.Slots.Where(i=>child[i]==null))
        {
            Assert.True(child.Insert(i,child.Probe(i,true)!));
            foreach (int t in new[]{0,1})
                Assert.Equal(child.Slots.Count(j=>child.TypeOf(j)==t && child[j]==null),child.Missing(t));
        }
        Assert.Equal(0,child.MissingArea);
        Assert.True(output.TryPublish(child.Placed));
        Assert.Equal(2,output.Count);
        Assert.Equal((2,1),(parent.Missing(0),parent.Missing(1)));
    }

    [Fact]
    public void OffAndIneligibleStepsReplayOriginalOperatorsAndAcceptanceDraws()
    {
        var (space,state,output,end,_) = Dense();
        var search = new Alns(space,output,end,Stopwatch.StartNew(),1,1,default);
        var stats = new FailureStats();
        var current = new RetainedState(state,8);
        var worse = state.Clone();
        worse.Remove(0);
        var trial = new RetainedState(worse,0,true);
        var expected = new Random(1);
        var actual = new Random(1);
        for (int step=1; step<=72; step++)
        {
            int arm = step%18;
            double fraction = new[]{0.05,0.10,0.20}[arm/6];
            var mode = step<=36 || arm%6==5 ? FailureMode.Off : FailureMode.Uniform;
            Assert.Equal(Alns.Destroy(state,arm%3,fraction,expected),
                search.ChooseDestroy(state.Clone(),arm,2,actual,mode,8,0,step,stats,out bool replaced));
            Assert.False(replaced);
            bool accept = expected.NextDouble() < 0.06;
            Assert.Equal(accept && step%8!=0 ? trial : current,
                current.AfterTrial(trial,current,worse.MissingArea,step,actual));
            Assert.Equal(expected.Next(),actual.Next());
        }
        Assert.Equal(0,stats.Attempts);
    }

    [Fact]
    public void RejectionRollbackAndTargetRefreshRestoreOnlyTheirOwnEvidence()
    {
        var (space,state,output,end,_) = Dense();
        var parent = new RetainedState(state,8);
        var child = state.Clone();
        child.Remove(0);
        var trial = new RetainedState(child,0,true);
        var best = new RetainedState(state.Clone(),9);
        Assert.Equal(parent,parent.AfterTrial(trial,best,child.MissingArea,1,new(1)));
        Assert.Equal(best,trial.AfterTrial(parent,best,state.MissingArea,8,new(1)));
        Assert.Equal(parent,trial.AfterTrial(parent,best,state.MissingArea,1,new(1)));
        Assert.Null(new RetainedState(state,0).EligibleSlot);
        Assert.Null(new RetainedState(state,16).EligibleSlot);
        Assert.Null(new RetainedState(new SearchState(space,output.Best,end,default,new())).EligibleSlot);
        Assert.Equal(8,parent.EligibleSlot);
        Assert.False(parent.FromReplacement);
        Assert.Equal(8,state.Missing(0));
        Assert.Throws<InvalidDataException>(()=>output.TryPublish(child.Placed));
        Assert.Throws<InvalidDataException>(()=>output.TryPublish(state.Placed.Select(p=>p with {Anchor=new(1,1)})));
        Assert.Equal(1,output.Count);
    }

    [Fact]
    public void CancellationDuringGenerationLeavesParentAndCheckpointUntouched()
    {
        var (space,state,output,end,_) = Dense();
        var saved = output.Best;
        using var stop = new CancellationTokenSource();
        Assert.Throws<OperationCanceledException>(()=>FailureDestroy.Generate(state.Clone(),space,8,2,
            new(1),end,stop.Token,new(),(_,_)=>stop.Cancel()));
        Assert.Equal(saved.Poses.ToArray(),state.Placed.ToArray());
        Assert.Same(saved,output.Best);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void ActualReplacementOnlyOnScheduledStepsAndNoForcedInsertion(bool ranked)
    {
        var (space,state,output,end,_) = Dense();
        var search = new Alns(space,output,end,Stopwatch.StartNew(),1,1,default);
        var stats = new FailureStats();
        var mode = ranked ? FailureMode.Ranked : FailureMode.Uniform;
        for (int arm=0; arm<18; arm++)
        {
            var clone = state.Clone();
            var victims = search.ChooseDestroy(clone,arm,2,new(1),mode,8,0,arm,stats,out bool replaced);
            Assert.Equal(arm%6==5,replaced);
            if (replaced) Assert.InRange(victims.Length,1,arm==17 ? 2 : 1);
            Assert.Null(clone[8]);
            Assert.Equal(8,clone.Missing(0));
        }
        Assert.Equal(3,stats.Replacements);
        Assert.Equal(18,stats.Eligible);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void FixedWorkerTraceRetainsFirstFailureAndReplaysOffDrawOrder(bool enabled)
    {
        var poses = Enumerable.Range(0,9).Select(i=>new Placement(i/8,1,new(1+3*i,1),0)).ToArray();
        var (space,_,output,end,_) = Setup("""
            {"L":26,"W":3,"pieces":[{"id":"c","quantity":8,"radius":1},{"id":"d","quantity":1,"radius":1}]}
            """,poses);
        using var stop = new CancellationTokenSource();
        var random = new Random(1);
        int step = 0;
        RetainedState? expected = null, best = null;
        var search = new Alns(space,output,end,Stopwatch.StartNew(),1,1,stop.Token)
        {
            Trace = (arm,victims,parent,child) =>
            {
                Assert.Equal(step%18,arm);
                if (step==0)
                {
                    Assert.Null(parent.EligibleSlot);
                    Assert.Empty(victims);
                    best = parent;
                }
                else if (!enabled)
                {
                    Assert.Equal(expected!.Value,parent);
                    double fraction = new[]{0.05,0.10,0.20}[arm/6];
                    Assert.Equal(Alns.Destroy(parent.State,arm%3,fraction,random),victims);
                }
                Assert.Equal(1,output.Count);
                double first = random.NextDouble(), second = random.NextDouble();
                if (enabled)
                {
                    if (step==0) Assert.Equal(first>second ? 9 : 17,child.EligibleSlot);
                    Assert.NotNull(child.EligibleSlot);
                    Assert.Null(child.State[child.EligibleSlot!.Value]);
                }
                else
                {
                    Assert.Null(child.EligibleSlot);
                    expected = child.State.MissingArea <= parent.State.MissingArea || random.NextDouble()<0.06
                        ? child : parent;
                    if ((step+1)%8==0) expected = best;
                }
                if (++step==36) stop.Cancel();
            }
        };
        search.Run(failureMode:enabled ? FailureMode.Ranked : FailureMode.Off);
        Assert.Equal(36,step);
        if (enabled) Assert.Contains("replacement_attempts=6 ",search.Metrics(0));
        Assert.Equal(poses,output.Best.Poses.ToArray());
    }

    [Theory]
    [InlineData("lns-restart")]
    [InlineData("lns-eject")]
    [InlineData("adaptive")]
    [InlineData("adaptive-mix")]
    [InlineData("fidelity")]
    [InlineData("uniform")]
    [InlineData("ranked")]
    public void ModeIsolationAndValidatedGain(string mode)
    {
        var (space,_,output,end,_) = Setup("""
            {"L":11,"W":5,"pieces":[{"id":"p","quantity":1,"vertices":[[0,0],[5,0],[5,5],[0,5]]}]}
            """, new Placement(0,1,default,0));
        var search = new Alns(space,output,end,Stopwatch.StartNew(),1,1,default);
        var failure = mode=="uniform" ? FailureMode.Uniform : mode=="ranked" ? FailureMode.Ranked : FailureMode.Off;
        search.Run(mode=="lns-restart",mode=="lns-eject",mode is "adaptive" or "adaptive-mix" or "fidelity",
            mode=="fidelity",mode=="adaptive-mix",failure);
        Assert.Equal(2,output.Count);
        string metrics = search.Metrics(0);
        Assert.DoesNotContain("first_gain_s=none",metrics);
        Assert.Equal(failure!=FailureMode.Off,metrics.Contains("eligible_slots="));
    }
}
