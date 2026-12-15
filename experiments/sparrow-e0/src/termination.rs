use jagua_rs::probs::spp::entities::SPSolution;
use sparrow::util::{
    listener::{ReportType, SeparationProgress, SeparationResult, SolutionListener},
    terminator::Terminator,
};
use std::{
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    },
    time::{Duration, Instant},
};

pub struct Stop {
    pub until: Instant,
    pub signal: Arc<AtomicBool>,
}
impl Terminator for Stop {
    fn kill(&self) -> bool {
        self.signal.load(Ordering::Acquire) || Instant::now() >= self.until
    }
    fn new_timeout(&mut self, d: Duration) {
        self.until = self.until.min(Instant::now() + d);
    }
    fn timeout_at(&self) -> Option<Instant> {
        Some(self.until)
    }
}

pub struct Audit<'a> {
    pub width: f32,
    pub height: f32,
    pub demand: &'a [usize],
    pub result: Option<SeparationResult>,
    pub valid: bool,
}
impl Audit<'_> {
    pub fn check(&self, s: &SPSolution) -> bool {
        let mut counts = vec![0; self.demand.len()];
        for pi in s.layout_snapshot().placed_items().values() {
            let Some(n) = counts.get_mut(pi.item().idx()) else {
                return false;
            };
            *n += 1;
        }
        s.strip_width() == self.width
            && s.strip().fixed_height == self.height
            && counts == self.demand
    }
}
impl SolutionListener for Audit<'_> {
    fn report(&mut self, _: ReportType, s: &SPSolution) {
        self.valid &= self.check(s);
    }
    fn report_separation_progress(&mut self, p: SeparationProgress) {
        self.valid &= p.strip_width == self.width && p.min_loss.is_finite();
    }
    fn report_separation_result(&mut self, r: SeparationResult) {
        self.result = Some(r);
    }
}
