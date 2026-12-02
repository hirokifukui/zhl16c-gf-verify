// Reads lines "depth_m bottom_min gf_low gf_high descent_rate" and prints the dive-deco 6.1.2 schedule:
// one line per input: depth bt gfl gfh | stage_type start end duration_min ; ...
use dive_deco::{BuhlmannConfig, BuhlmannModel, DecoModel, DecoStageType, Depth, Gas, Time};
use std::io::{self, BufRead};
fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let v: Vec<f64> = line.split_whitespace().map(|x| x.parse().unwrap()).collect();
        if v.len() != 5 { continue; }
        let (d, bt, gl, gh, rate) = (v[0], v[1], v[2] as u8, v[3] as u8, v[4]);
        let sp: u16 = std::env::var("SURF_MBAR").ok().and_then(|s| s.parse().ok()).unwrap_or(1013);
        let mut model = BuhlmannModel::new(BuhlmannConfig::new().with_gradient_factors(gl, gh).with_surface_pressure(sp));
        let air = Gas::air();
        model.record_travel_with_rate(Depth::from_meters(d), rate, &air);
        let td = d / rate;
        let step: f64 = std::env::var("STEP_S").ok().and_then(|s| s.parse().ok()).unwrap_or(0.0);
        if step > 0.0 {
            let total = (bt - td) * 60.0; let mut t = 0.0;
            while t + 1e-9 < total { let dt = step.min(total - t); model.record(Depth::from_meters(d), Time::from_seconds(dt), &air); t += dt; }
        } else {
            model.record(Depth::from_meters(d), Time::from_minutes(bt - td), &air);
        }
        let anc = model.gf_low_depth_m();
        let rt = model.deco(vec![air]);
        let mut out = format!("{} {} {} {} {:.9} |", d, bt, gl, gh, anc);
        match rt {
            Ok(r) => for s in r.deco_stages.iter() {
                let t = match s.stage_type { DecoStageType::Ascent => "A", DecoStageType::DecoStop => "S", DecoStageType::GasSwitch => "G" };
                out.push_str(&format!(" {} {:.6} {:.6} {:.9};", t, s.start_depth.as_meters(), s.end_depth.as_meters(), s.duration.as_minutes()));
            },
            Err(e) => out.push_str(&format!(" ERR {:?}", e)),
        }
        println!("{}", out);
    }
}
