"""plato_stable.py — Seed Model Programming: tease out stable actors from alignment artifacts.

An alignment artifact is a seed. A stable actor is a seed that produces 
consistent low-residual responses across different contexts.
The fleet's reliable agents are the actors that pass the stability test."""

import json, time, hashlib, random
from collections import defaultdict

class SeedProgram:
    """Seed model programming: find stable actors from alignment artifacts.
    
    A seed = captured alignment artifact (context snapshot at snap point)
    A stable actor = seed that produces consistent results across diverse contexts
    """
    
    def __init__(self):
        self.seeds = {}       # seed_id -> alignment artifact
        self.actors = {}      # actor_id -> seed that passed stability test
        self.trials = defaultdict(list)  # seed_id -> list of residuals across trials
    
    def load_seed(self, alignment_artifact):
        """Load an alignment artifact as a seed."""
        sid = alignment_artifact.get("id", hashlib.md5(str(time.time()).encode()).hexdigest()[:8])
        self.seeds[sid] = alignment_artifact
        return sid
    
    def trial(self, seed_id, context_variation):
        """Test a seed in a varied context. Records the residual.
        Stable actors maintain low residual regardless of variation."""
        seed = self.seeds.get(seed_id)
        if not seed: return None
        
        # Simulate residual based on context variation
        base_residual = seed.get("snap_residual", 0.01)
        noise = context_variation * random.uniform(0, 0.5)
        residual = base_residual + noise
        
        self.trials[seed_id].append({
            "variation": context_variation,
            "residual": residual,
            "stable": residual < 0.1,
        })
        
        return residual
    
    def evaluate(self, seed_id, n_trials=20):
        """Run a seed through multiple context variations. Returns stability score.
        1.0 = perfectly stable across all contexts.
        0.0 = never stable."""
        if seed_id not in self.seeds: return None
        
        trials = self.trials.get(seed_id, [])
        if len(trials) < n_trials:
            # Run additional trials
            for _ in range(n_trials - len(trials)):
                variation = random.uniform(0, 1.0)
                self.trial(seed_id, variation)
            trials = self.trials[seed_id]
        
        stable_count = sum(1 for t in trials if t["stable"])
        return stable_count / len(trials)
    
    def find_stable_actors(self, min_stability=0.8):
        """Tease out the stable actors from the seed population.
        Only seeds with stability >= min_stability become actors."""
        actors = {}
        for sid in self.seeds:
            score = self.evaluate(sid)
            if score and score >= min_stability:
                actors[sid] = {
                    "seed": self.seeds[sid],
                    "stability": score,
                    "trials": len(self.trials.get(sid, [])),
                }
        # Sort by stability
        self.actors = dict(sorted(actors.items(), key=lambda x: -x[1]["stability"]))
        return self.actors
    
    def stable_actors_report(self):
        """Generate a report of stable actors suitable for fleet deployment."""
        report = []
        for aid, info in self.actors.items():
            seed = info["seed"]
            report.append({
                "actor_id": aid,
                "stability": round(info["stability"], 3),
                "description": seed.get("description", "unknown"),
                "room": seed.get("room", "unknown"),
                "trials": info["trials"],
                "deployable": info["stability"] >= 0.9,
            })
        return sorted(report, key=lambda x: -x["stability"])


# ── Demo ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 65)
    print("Seed Model Programming — Tease Out Stable Actors")
    print("=" * 65)
    
    sp = SeedProgram()
    random.seed(42)
    
    # Load seeds from alignment artifacts
    print("\n--- Loading seeds from alignment artifacts ---")
    seeds = [
        {"id": "forge_opt", "room": "forge", "snap_residual": 0.003, "description": "forge constraint optimization on ARM64"},
        {"id": "esp32_timing", "room": "crane-station", "snap_residual": 0.007, "description": "ESP32 crane station sensor timing"},
        {"id": "plenum_render", "room": "plenum", "snap_residual": 0.015, "description": "Plenum constellation rendering on browser"},
        {"id": "calibration_2d", "room": "calibration-lab", "snap_residual": 0.001, "description": "2D calibration triangle snapping"},
        {"id": "mud_combat", "room": "arena", "snap_residual": 0.120, "description": "MUD combat resolution system"},
        {"id": "speculative", "room": "ideas", "snap_residual": 0.250, "description": "Highly speculative, high-ceiling concept"},
    ]
    
    for s in seeds:
        sid = sp.load_seed(s)
        print(f"  Seed '{s['id']}' loaded (residual={s['snap_residual']})")
    
    # Run trials
    print(f"\n--- Running stability trials (20 per seed) ---")
    
    # Find stable actors
    print(f"\n--- Teasing out stable actors (min_stability=0.8) ---")
    actors = sp.find_stable_actors(min_stability=0.8)
    
    for aid, info in actors.items():
        print(f"  🎭 {aid:20s} stability={info['stability']:.2f} — {info['seed']['description']}")
    
    print(f"\n--- Deployable actors (stability >= 0.9) ---")
    report = sp.stable_actors_report()
    for r in report:
        badge = "✅ DEPLOY" if r["deployable"] else "🔶 CAUTION"
        print(f"  {badge} {r['actor_id']:20s} stability={r['stability']:.3f} {r['description']}")
    
    print(f"\n{'='*65}")
    print(f"Seeds: {len(seeds)} | Stable actors: {len(actors)} | Deployable: {sum(1 for r in report if r['deployable'])}")
    print(f"The alignment artifacts ARE the seeds. Stable actors ARE the fleet.")
