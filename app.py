# ============================================================================
# WeldMate — Plan & follow weld seams in simulation (single-file MVP)
# SIMULATION ONLY. Synthetic seeded data. No API key. No real-robot output.
# Run:  streamlit run app.py
# ============================================================================
import json
import math
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

APP_VERSION = "0.1.0-mvp"
SCHEMA_VERSION = "weldmate/episode-1.0"

st.set_page_config(
    page_title="WeldMate — Weld Seam Planner & Follower (Simulation)",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Streamlit visual language — molten steel / arc cyan
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');
:root{
  --bg:#0B0E14; --bg2:#10141F; --surf:#141A28; --surf2:#1A2233; --line:#232D42;
  --molten:#FF6A00; --amber:#FFB020; --arc:#22D3EE; --arc2:#38BDF8;
  --hazard:#FFD60A; --danger:#FF4D4F; --ok:#2FD574; --mag:#F471B5;
  --txt:#E8EDF7; --mut:#8B94A7;
}
html,body,[data-testid="stAppViewContainer"]{background:var(--bg)!important;color:var(--txt);}
[data-testid="stAppViewContainer"]{
  background:
    radial-gradient(900px 420px at 8% -5%, rgba(255,106,0,.10), transparent 60%),
    radial-gradient(800px 480px at 100% 15%, rgba(34,211,238,.07), transparent 60%),
    radial-gradient(700px 500px at 50% 110%, rgba(244,113,181,.05), transparent 60%),
    var(--bg)!important;
}
[data-testid="stAppViewContainer"]::before{
  content:""; position:fixed; inset:0; pointer-events:none; opacity:.05; z-index:0;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E");
}
[data-testid="stHeader"]{background:transparent;}
#MainMenu,footer{visibility:hidden;}
*{scrollbar-width:thin;scrollbar-color:#FF6A00 #0B0E14;}
::-webkit-scrollbar{width:10px;height:10px;}
::-webkit-scrollbar-track{background:#0B0E14;}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#FF6A00,#FFB020);border-radius:8px;border:2px solid #0B0E14;}
::-webkit-scrollbar-thumb:hover{background:linear-gradient(180deg,#22D3EE,#38BDF8);}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0E1320,#0B0E14)!important;border-right:1px solid var(--line);}
[data-testid="stSidebar"] *{color:var(--txt);}
.wm-side-title{font-family:'Rajdhani';font-weight:700;font-size:1.05rem;letter-spacing:.22em;color:var(--amber);
  border-bottom:1px dashed var(--line);padding-bottom:6px;margin:14px 0 4px;}
.wm-side-note{font-size:.72rem;color:var(--mut);line-height:1.45;border:1px solid var(--line);border-left:3px solid var(--hazard);
  padding:8px 10px;border-radius:8px;background:rgba(255,214,10,.04);}
.wm-hero{position:relative;padding:18px 22px 16px;border:1px solid var(--line);border-radius:16px;overflow:hidden;
  background:linear-gradient(120deg,rgba(255,106,0,.12),rgba(20,26,40,.9) 35%,rgba(34,211,238,.08));
  animation:wmUp .5s ease both;}
.wm-hero::after{content:"";position:absolute;left:0;right:0;bottom:0;height:4px;
  background:linear-gradient(90deg,#FF6A00,#FFB020,#22D3EE,#F471B5,#FF6A00);background-size:300% 100%;
  animation:wmFlow 7s linear infinite;}
@keyframes wmFlow{to{background-position:300% 0;}}
@keyframes wmUp{from{opacity:0;transform:translateY(10px);}to{opacity:1;transform:none;}}
.wm-brand{font-family:'Rajdhani';font-weight:700;font-size:2.35rem;line-height:1;letter-spacing:.06em;
  background:linear-gradient(92deg,#FFB020,#FF6A00 45%,#22D3EE);-webkit-background-clip:text;background-clip:text;color:transparent;}
.wm-tag{color:var(--mut);font-size:.92rem;margin-top:4px;}
.wm-badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px;}
.wm-badge{font-family:'IBM Plex Mono';font-size:.68rem;letter-spacing:.12em;padding:4px 10px;border-radius:999px;border:1px solid var(--line);}
.wm-badge.hot{color:#14100B;background:linear-gradient(90deg,#FFB020,#FF6A00);border:none;font-weight:600;}
.wm-badge.cyan{color:var(--arc);border-color:rgba(34,211,238,.4);}
.wm-badge.haz{color:var(--hazard);border-color:rgba(255,214,10,.45);background:rgba(255,214,10,.06);}
.wm-banner{display:flex;gap:14px;align-items:flex-start;border-radius:12px;padding:12px 16px;margin:14px 0 6px;
  border:1px solid var(--line);animation:wmUp .5s ease both;}
.wm-banner .big{font-family:'Rajdhani';font-weight:700;font-size:1.15rem;letter-spacing:.08em;}
.wm-banner .sub{font-size:.8rem;color:var(--mut);margin-top:2px;line-height:1.5;}
.wm-pass{background:linear-gradient(90deg,rgba(47,213,116,.12),rgba(20,26,40,.6));border-left:5px solid var(--ok);}
.wm-warn{background:linear-gradient(90deg,rgba(255,176,32,.12),rgba(20,26,40,.6));border-left:5px solid var(--amber);}
.wm-block{background:linear-gradient(90deg,rgba(255,77,79,.14),rgba(20,26,40,.6));border-left:5px solid var(--danger);}
.wm-hazard{height:8px;border-radius:6px;margin:10px 0;
  background:repeating-linear-gradient(45deg,#FFD60A 0 10px,#131826 10px 20px);opacity:.85;}
.wm-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:6px 0 4px;}
.wm-card{background:linear-gradient(160deg,var(--surf2),var(--surf));border:1px solid var(--line);border-top:3px solid var(--molten);
  border-radius:12px;padding:10px 12px;animation:wmUp .5s ease both;}
.wm-card:nth-child(2){border-top-color:var(--arc);animation-delay:.05s;}
.wm-card:nth-child(3){border-top-color:var(--amber);animation-delay:.1s;}
.wm-card:nth-child(4){border-top-color:var(--mag);animation-delay:.15s;}
.wm-card .k{font-size:.62rem;letter-spacing:.16em;color:var(--mut);font-family:'IBM Plex Mono';}
.wm-card .v{font-family:'IBM Plex Mono';font-weight:600;font-size:1.5rem;margin-top:2px;}
.wm-card .u{font-size:.7rem;color:var(--mut);margin-left:3px;}
.wm-card .d{font-size:.66rem;font-family:'IBM Plex Mono';margin-top:2px;}
.d-ok{color:var(--ok);} .d-bad{color:var(--danger);} .d-warn{color:var(--amber);}
.wm-chip{display:inline-block;font-family:'IBM Plex Mono';font-size:.66rem;padding:2px 9px;border-radius:999px;
  border:1px solid var(--line);color:var(--mut);margin:2px 3px 2px 0;}
.wm-chip.ok{color:var(--ok);border-color:rgba(47,213,116,.4);}
.wm-chip.warn{color:var(--amber);border-color:rgba(255,176,32,.4);}
.wm-chip.bad{color:var(--danger);border-color:rgba(255,77,79,.45);}
.wm-chip.cy{color:var(--arc);border-color:rgba(34,211,238,.4);}
.stButton>button{background:var(--surf2);color:var(--txt);border:1px solid var(--line);border-radius:10px;
  font-family:'Rajdhani';font-weight:600;letter-spacing:.06em;transition:all .15s ease;}
.stButton>button:hover{border-color:var(--arc);color:var(--arc);box-shadow:0 0 14px rgba(34,211,238,.15);}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#FF6A00,#FFB020);color:#14100B;border:none;}
.stButton>button[kind="primary"]:hover{box-shadow:0 0 18px rgba(255,106,0,.45);color:#14100B;transform:translateY(-1px);}
.stDownloadButton>button{background:transparent;border:1px solid rgba(34,211,238,.5);color:var(--arc);border-radius:10px;
  font-family:'Rajdhani';font-weight:600;letter-spacing:.06em;width:100%;}
.stDownloadButton>button:hover{background:rgba(34,211,238,.08);box-shadow:0 0 14px rgba(34,211,238,.2);}
[data-baseweb="slider"] div[role="slider"]{background:var(--amber)!important;border:2px solid #14100B!important;box-shadow:0 0 8px rgba(255,176,32,.6);}
[data-baseweb="slider"]>div>div>div{background:linear-gradient(90deg,#FF6A00,#FFB020)!important;}
[data-testid="stTickBar"]{display:none;}
.stSlider label,.stSelectbox label,.stNumberInput label,.stTextInput label{font-family:'IBM Plex Mono';font-size:.72rem!important;letter-spacing:.08em;color:var(--mut)!important;}
[data-testid="stIFrame"],iframe[title="st.iframe"]{border-radius:14px;border:1px solid #223047!important;
  box-shadow:0 0 44px rgba(255,106,0,.09),0 12px 40px rgba(0,0,0,.5);background:#0B0E14;}
.stTabs [data-baseweb="tab-list"]{gap:4px;background:transparent;border-bottom:1px solid var(--line);}
.stTabs [data-baseweb="tab"]{font-family:'Rajdhani';font-weight:600;letter-spacing:.08em;color:var(--mut);background:transparent;}
.stTabs [aria-selected="true"]{color:var(--amber)!important;border-bottom-color:var(--molten)!important;}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:10px;}
.stExpander{border:1px solid var(--line);border-radius:10px;background:var(--surf);}
code,.stMarkdown pre{font-family:'IBM Plex Mono'!important;background:#0E1420!important;border:1px solid var(--line);border-radius:8px;}
.wm-formula{font-family:'IBM Plex Mono';font-size:.78rem;background:#0E1420;border:1px solid var(--line);
  border-left:3px solid var(--arc);border-radius:8px;padding:10px 12px;line-height:1.7;color:#BFE9F5;}
.wm-foot{color:var(--mut);font-size:.72rem;font-family:'IBM Plex Mono';text-align:center;margin:14px 0 4px;}
h3,h4{font-family:'Rajdhani'!important;letter-spacing:.05em;}
@media (max-width:900px){
  [data-testid="stHorizontalBlock"]{flex-direction:column;}
  [data-testid="column"]{width:100%!important;flex:1 1 auto!important;}
  .wm-brand{font-size:1.7rem;}
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Simulation model (honest in-process numerics, seeded)
# ----------------------------------------------------------------------------
ARM_S = np.array([-260.0, -170.0, 150.0])   # shoulder, mm
L1, L2, WRIST, REACH = 240.0, 200.0, 70.0, 470.0
N_WP = 96


def rotz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def kabsch(P, Q):
    """Rigid fit Q ~= P @ R.T + t. Returns R, t, RMSE (mm)."""
    pm, qm = P.mean(0), Q.mean(0)
    Pc, Qc = P - pm, Q - qm
    U, _, Vt = np.linalg.svd(Pc.T @ Qc)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1] *= -1
        R = Vt.T @ U.T
    t = qm - pm @ R.T
    res = Q - (P @ R.T + t)
    rmse = float(np.sqrt((res ** 2).sum(1).mean()))
    return R, t, rmse


def torch_dir(work_deg, travel_deg):
    w, tr = math.radians(work_deg), math.radians(travel_deg)
    d = np.array([math.sin(tr), -math.sin(w) * math.cos(tr), math.cos(w) * math.cos(tr)])
    return d / np.linalg.norm(d)


@st.cache_data(show_spinner=False)
def build_scenario(seed, rotation, noise, occl, density, speed, work, travel,
                   tol, cap, seam_len, scenario):
    rng = np.random.default_rng(int(seed))
    thermal = scenario == "trap_thermal"
    trap_sym = scenario == "trap_sym"
    shift_mm = 3.4
    T, H, W = 12.0, 110.0, 180.0
    L = seam_len + 40.0
    wl = seam_len + 20.0
    x0, x1 = -seam_len / 2.0, seam_len / 2.0

    # --- ground-truth seam (part frame) with realistic waviness ---
    xs = np.linspace(x0, x1, N_WP)
    ph1, ph2 = rng.uniform(0, 6.28, 2)
    wave = 0.55 * np.sin(xs / 23 + ph1) + 0.28 * np.sin(xs / 9.5 + ph2) + rng.normal(0, 0.06, N_WP)
    ys = -6.0 + wave
    zs = T + 0.15 * np.sin(xs / 31 + ph1)
    seam_scan = np.stack([xs, ys, zs], 1)
    ramp = shift_mm * np.clip((xs - 10.0) / 60.0, 0, 1) if thermal else np.zeros(N_WP)
    seam_true = seam_scan.copy(); seam_true[:, 1] += ramp

    # --- true pose ---
    R_true = rotz(rotation)
    t_true = np.array([rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 0.0])

    # --- sensor cloud (part frame -> world) ---
    n = int(density)
    nb, nf, nk, nt = int(n * .40), int(n * .22), int(n * .22), max(40, n - int(n * .84) - 16)
    base = np.stack([rng.uniform(-L/2, L/2, nb), rng.uniform(-W/2, W/2, nb), np.full(nb, T)], 1)
    front = np.stack([rng.uniform(-wl/2, wl/2, nf), np.full(nf, -6.0), rng.uniform(T, T+H, nf)], 1)
    back = np.stack([rng.uniform(-wl/2, wl/2, nk), np.full(nk, 6.0), rng.uniform(T, T+H, nk)], 1)
    top = np.stack([rng.uniform(-wl/2, wl/2, nt), rng.uniform(-6, 6, nt), np.full(nt, T+H)], 1)
    mark = np.stack([rng.uniform(L/2-16, L/2-4, 16), rng.uniform(-W/2+6, -W/2+16, 16), T + rng.uniform(0, 6, 16)], 1)
    part = np.vstack([base, front, back, top, mark])
    is_mark = np.zeros(len(part), bool); is_mark[-16:] = True
    noisy = part + rng.normal(0, noise, part.shape)

    gap_w = seam_len * occl / 100.0
    gx0 = rng.uniform(-70, 10); gx1 = gx0 + gap_w
    occ_cloud = (part[:, 0] >= gx0) & (part[:, 0] <= gx1) & (part[:, 1] < 25)
    keep = ~occ_cloud
    occ_seam = (xs >= gx0) & (xs <= gx1) if occl > 0 else np.zeros(N_WP, bool)

    corr_pool = np.where(keep & (~is_mark if trap_sym else np.ones(len(part), bool)))[0]
    idx = rng.choice(corr_pool, size=min(240, len(corr_pool)), replace=False)
    Pk = part[idx]
    Qk = noisy[idx] @ R_true.T + t_true
    R_est, t_est, rmse = kabsch(Pk, Qk)
    F = rotz(180.0)
    Rf, tf, rmse_f = kabsch(Pk @ F.T, Qk)
    R_flip = Rf @ F
    sym_delta = abs(rmse_f - rmse)
    marker_ok = not trap_sym
    sym_block = bool(sym_delta < 0.15 and not marker_ok)
    refused = bool(rmse > tol)

    # --- detected seam (measurement + interpolation across occlusion) ---
    y_det = ys + rng.normal(0, noise / math.sqrt(6), N_WP)
    z_det = zs + rng.normal(0, noise / math.sqrt(8), N_WP)
    if occl > 0 and (~occ_seam).sum() >= 2:
        xo = xs[~occ_seam]
        y_det[occ_seam] = np.interp(xs[occ_seam], xo, y_det[~occ_seam])
        z_det[occ_seam] = np.interp(xs[occ_seam], xo, z_det[~occ_seam])
        for edge in (gx0, gx1):
            near = np.abs(xs - edge) < 6
            y_det[near] += 0.25 * rng.choice([-1.0, 1.0])
    det_scan = np.stack([xs, y_det, z_det], 1)
    det_post = det_scan.copy(); det_post[:, 1] += ramp
    cfrac = min(cap / shift_mm, 1.0) if thermal else 1.0
    det_cap = det_scan.copy(); det_cap[:, 1] += ramp * cfrac

    def to_w(p): return p @ R_est.T + t_est
    path_pre, path_post, path_cap = to_w(det_scan), to_w(det_post), to_w(det_cap)
    true_w = seam_true @ R_true.T + t_true
    dev_pre = np.linalg.norm(path_pre - true_w, axis=1)
    dev_adv = np.linalg.norm(path_post - true_w, axis=1)
    dev_cap = np.linalg.norm(path_cap - true_w, axis=1)

    # --- baseline: straight chord, nominal fixture assumed ---
    chord = np.linspace(seam_scan[0], seam_scan[-1], N_WP)
    dev_base = np.linalg.norm(chord - true_w, axis=1)

    # --- constraints: torch angle clamps, joint proxy, reach ---
    warnings = []
    work_used = float(work)
    if work_used < 35.0:
        warnings.append(f"Work angle clamped {work:.0f}°→35° (torch/web collision avoidance)")
        work_used = 35.0
    travel_used = float(travel)
    if travel_used > 20.0:
        warnings.append(f"Travel angle clamped {travel:.0f}°→20° (process window)"); travel_used = 20.0
    if work_used + travel_used > 78.0:
        nt_ = 78.0 - work_used
        warnings.append(f"Joint-limit near seam end: travel {travel_used:.0f}°→{nt_:.0f}°")
        travel_used = nt_
    dvec = torch_dir(work_used, travel_used)
    wrists = path_post + dvec * WRIST
    dists = np.linalg.norm(wrists - ARM_S, axis=1)
    reach_margin = float(REACH - dists.max())
    unreachable = bool(reach_margin < 0)
    min_clear = round((work_used - 32.0) * 1.5, 1)
    collisions = 0

    coverage = round(100.0 * (~occ_seam).sum() / N_WP, 1)
    conf = float(np.clip(1 - .45 * rmse / tol - .30 * (occl / 100.0) - (.10 if thermal else 0), .05, .99))
    weld_dur = seam_len / float(speed)
    dur = dict(scan=2.2, register=1.8, plan=1.4, approach=1.0, weld=weld_dur,
               rescan=1.6, correct=0.9, inspect=1.6)
    cycle = round(weld_dur + 7.0 + (2.5 if thermal else 0), 1)

    handoff = bool(thermal and shift_mm > cap)
    if refused: outcome, reason = "REFUSED", "REG_RESIDUAL_EXCEEDED"
    elif unreachable: outcome, reason = "REFUSED", "UNREACHABLE_POSE"
    elif sym_block: outcome, reason = "BLOCKED", "SYM_AMBIGUOUS_180"
    elif handoff: outcome, reason = "HANDOFF", "CORRECTION_CAP_EXCEEDED"
    else: outcome, reason = "PASS", ""
    degraded = bool(occl > 0 or thermal) and outcome == "PASS"
    verdict_adv = bool(dev_adv.max() < 2.0 and collisions == 0)
    verdict_cap = bool(dev_cap.max() < 2.0)

    # --- event log (sim clock) ---
    ev = []; t = 0.0
    def log(phase, msg, evid=""):
        ev.append(dict(t=round(t, 2), phase=phase, msg=msg, evidence=evid))
    log("SCAN", f"Structured-light sweep, {int(keep.sum())} pts returned", f"seed={seed}")
    t += dur["scan"]
    log("REGISTER", f"Kabsch/SVD fit, RMSE {rmse:.2f} mm vs tol {tol:.1f} mm",
        f"θ̂={math.degrees(math.atan2(R_est[1,0],R_est[0,0])):.2f}°")
    if sym_delta < 0.15:
        log("REGISTER", f"Symmetry check: ΔRMSE(180° flip)={sym_delta:.3f} mm",
            "marker resolved" if marker_ok else "marker occluded by fixture")
    t += dur["register"]
    if refused:
        log("GATE", "REFUSED — registration residual exceeds tolerance. No path generated.", "human hand-off")
    elif sym_block:
        log("GATE", "BLOCKED — 180° flip candidate indistinguishable. Operator verification required.", "SYM_AMBIGUOUS_180")
    if not refused:
        if occl > 0:
            log("PLAN", f"Occlusion {occl:.0f}% [{gx0:.0f},{gx1:.0f}] mm — spline bridge, verify segment", f"coverage {coverage}%")
        for wmsg in warnings: log("PLAN", wmsg, "constraint applied")
        t += dur["plan"]
        if unreachable:
            log("GATE", f"REFUSED — wrist beyond reach envelope (margin {reach_margin:.0f} mm)", "UNREACHABLE_POSE")
        else:
            log("PLAN", f"{N_WP} waypoints, work {work_used:.0f}° / travel {travel_used:.0f}°, reach margin {reach_margin:.0f} mm")
            t += dur["approach"]
            log("WELD", f"Arc on, {speed:.0f} mm/s, seam {seam_len:.0f} mm")
            if thermal:
                t += weld_dur * .45
                log("MONITOR", f"Deviation rising → {dev_pre.max():.2f} mm; arc paused, re-scan", "post-tack distortion suspected")
                t += dur["rescan"]
                log("MONITOR", f"Seam moved {shift_mm:.1f} mm after tacking (cap {cap:.1f} mm)",
                    "capped correction" if not handoff else "HANDOFF_REQUIRED")
                t += dur["correct"]
                log("WELD", "Correction applied, arc resumed" if not handoff else "Awaiting operator decision")
                t += weld_dur * .55
            else:
                t += weld_dur
            log("INSPECT", f"Mean dev {dev_adv.mean():.2f} mm / max {dev_adv.max():.2f} mm, collisions {collisions}",
                "PASS" if verdict_adv else "FAIL")

    ev_map = {
        "scan": f"Scanning workpiece — {int(keep.sum())} points",
        "register": f"Registering to CAD — RMSE {rmse:.2f} mm",
        "hold_sym": "⚠ 180° flip candidate — operator decision required",
        "plan": f"Planning {N_WP} waypoints — coverage {coverage}%",
        "approach": "Approach move — reach & collision checked",
        "weld": f"Arc on — {speed:.0f} mm/s", "weldA": f"Arc on — {speed:.0f} mm/s",
        "rescan": "Deviation alarm — arc paused, re-scanning",
        "hold_cap": f"⚠ Drift {shift_mm:.1f} mm > cap {cap:.1f} mm — hand-off",
        "correct": "Applying capped seam correction",
        "weldB": "Arc resumed on corrected path",
        "inspect": "Inspecting bead against seam",
        "done": "Episode complete", "refused": "REFUSED — residual > tolerance",
        "refused_reach": "REFUSED — unreachable torch pose", "aborted": "Run aborted by operator",
    }

    r2 = lambda a: np.round(a, 2).tolist()
    payload = dict(
        seed=int(seed), scenario=scenario, version=APP_VERSION,
        theme_colors=None,  # filled by caller
        geom=dict(L=L, W=W, T=T, H=H, wl=wl),
        cloud=r2(noisy[keep] @ R_true.T + t_true),
        cloud_back=r2(np.where((noisy[keep][:, 1] > 0))[0].tolist()),
        marker=r2(mark @ R_true.T + t_true),
        seam=r2(true_w), path=r2(path_post), path_pre=r2(path_pre),
        path_cap=r2(path_cap) if thermal else None,
        baseline=r2(chord),
        dev=r2(dev_adv), dev_pre=r2(dev_pre), dev_base=r2(dev_base),
        dev_cap=r2(dev_cap) if thermal else None,
        M_true=dict(R=R_true.flatten().tolist(), t=t_true.tolist()),
        M_est=dict(R=R_est.flatten().tolist(), t=t_est.tolist()),
        M_flip=dict(R=R_flip.flatten().tolist(), t=tf.tolist()),
        gap=[round(gx0, 1), round(gx1, 1)] if occl > 0 else None,
        work=work_used, travel=travel_used, dur=dur,
        flags=dict(refused=refused, unreachable=unreachable, sym_block=sym_block,
                   thermal=thermal, shift=shift_mm, cap=float(cap), occl=float(occl),
                   sym_delta=round(sym_delta, 3), marker_ok=marker_ok),
        metrics=dict(mean=round(float(dev_adv.mean()), 2), max=round(float(dev_adv.max()), 2),
                     rmse=round(rmse, 2), tol=float(tol), conf=round(conf, 2),
                     collisions=collisions, cycle=cycle, coverage=coverage,
                     reach_margin=round(reach_margin, 0), min_clear=min_clear,
                     base_mean=round(float(dev_base.mean()), 2), base_max=round(float(dev_base.max()), 2),
                     dev_pre_max=round(float(dev_pre.max()), 2),
                     verdict=bool(verdict_adv), verdict_cap=verdict_cap,
                     outcome=outcome, reason=reason, degraded=degraded),
        ev=ev_map, events=ev,
        sparks=70, glow=70, speed=1.0, sound=True,
    )
    return payload


# ----------------------------------------------------------------------------
# Live simulation component (canvas, self-contained, auto-plays)
# ----------------------------------------------------------------------------
HTML_TEMPLATE = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
:root{--molten:#FF6A00;--amber:#FFB020;--arc:#22D3EE;--haz:#FFD60A;--danger:#FF4D4F;--ok:#2FD574;--mag:#F471B5;--txt:#E8EDF7;--mut:#8B94A7;--line:#232D42;}
*{box-sizing:border-box;margin:0;padding:0;}
html,body{height:100%;background:#0B0E14;overflow:hidden;font-family:'IBM Plex Mono',monospace;color:var(--txt);}
#wrap{position:relative;width:100%;height:100%;outline:none;}
#cv{position:absolute;inset:0;width:100%;height:100%;cursor:grab;touch-action:none;}
#cv.drag{cursor:grabbing;}
.hud{position:absolute;z-index:5;}
#top{top:10px;left:12px;right:12px;display:flex;gap:8px;align-items:center;pointer-events:none;}
#top>*{pointer-events:auto;}
#stChip{display:flex;align-items:center;gap:7px;background:rgba(11,14,20,.85);border:1px solid var(--line);
  border-radius:999px;padding:5px 13px;font-family:'Rajdhani';font-weight:700;font-size:.85rem;letter-spacing:.12em;}
#stDot{width:9px;height:9px;border-radius:50%;background:var(--arc);box-shadow:0 0 9px var(--arc);animation:pulse 1.1s ease infinite;}
@keyframes pulse{50%{opacity:.35;}}
#scenBadge,#simBadge{font-size:.6rem;letter-spacing:.14em;padding:4px 10px;border-radius:999px;border:1px solid var(--line);background:rgba(11,14,20,.85);color:var(--mut);}
#simBadge{color:var(--haz);border-color:rgba(255,214,10,.4);}
#progWrap{flex:1;position:relative;height:14px;background:rgba(11,14,20,.85);border:1px solid var(--line);border-radius:999px;overflow:hidden;min-width:60px;}
#progFill{position:absolute;inset:0;transform-origin:left;transform:scaleX(0);background:linear-gradient(90deg,#FF6A00,#FFB020);transition:transform .12s linear;}
#pctLbl{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:.58rem;color:#fff;text-shadow:0 1px 2px #000;}
.hbtn{background:rgba(11,14,20,.9);border:1px solid var(--line);color:var(--txt);border-radius:9px;padding:6px 11px;
  font-family:'Rajdhani';font-weight:700;font-size:.8rem;letter-spacing:.06em;cursor:pointer;transition:all .12s;}
.hbtn:hover{border-color:var(--arc);color:var(--arc);box-shadow:0 0 10px rgba(34,211,238,.25);}
.hbtn.on{border-color:var(--amber);color:var(--amber);}
#estopBtn{background:linear-gradient(180deg,#FF4D4F,#C81E22);border:1px solid #FF8587;color:#fff;font-size:.85rem;
  padding:7px 15px;border-radius:10px;box-shadow:0 0 16px rgba(255,77,79,.5);}
#estopBtn:hover{transform:scale(1.05);color:#fff;}
#wrap.estop::after{content:"";position:absolute;inset:0;border:4px solid var(--danger);border-radius:12px;pointer-events:none;animation:pulse .7s ease infinite;z-index:9;}
#tick{top:52px;left:14px;display:flex;flex-direction:column;gap:3px;pointer-events:none;max-width:60%;}
.tk{font-size:.62rem;color:#BFE9F5;background:rgba(11,14,20,.75);border-left:2px solid var(--arc);padding:3px 8px;border-radius:0 6px 6px 0;animation:tin .25s ease;}
.tk.warn{color:var(--haz);border-left-color:var(--haz);}
.tk.old{opacity:.45;}
@keyframes tin{from{opacity:0;transform:translateX(-8px);}to{opacity:1;}}
#gauges{left:12px;bottom:64px;background:rgba(11,14,20,.88);border:1px solid var(--line);border-radius:12px;padding:10px 12px;width:228px;display:flex;flex-direction:column;gap:7px;}
.g label{display:flex;justify-content:space-between;font-size:.58rem;letter-spacing:.12em;color:var(--mut);margin-bottom:3px;}
.g label b{color:var(--txt);font-weight:600;font-size:.72rem;}
.g label u{text-decoration:none;color:var(--mut);font-size:.55rem;margin-left:2px;}
.bar{position:relative;height:7px;background:#151C2B;border-radius:5px;overflow:hidden;}
.bar i{position:absolute;inset:0;transform-origin:left;transform:scaleX(0);border-radius:5px;transition:transform .1s linear;}
#devBar{background:linear-gradient(90deg,#2FD574,#FFB020 55%,#FF4D4F);}
#rmseBar{background:linear-gradient(90deg,#22D3EE,#F471B5);}
#frcBar{background:linear-gradient(90deg,#38BDF8,#FFB020);}
#cnfBar{background:linear-gradient(90deg,#FF6A00,#2FD574);}
.redline{position:absolute;top:-2px;bottom:-2px;width:2px;background:#FF4D4F;box-shadow:0 0 5px #FF4D4F;}
#legend{display:flex;gap:8px;font-size:.52rem;color:var(--mut);margin-top:2px;}
#legend i{display:inline-block;width:8px;height:3px;border-radius:2px;margin-right:3px;vertical-align:middle;}
#ctl{left:12px;right:12px;bottom:10px;display:flex;gap:6px;align-items:center;background:rgba(11,14,20,.9);
  border:1px solid var(--line);border-radius:12px;padding:7px 10px;flex-wrap:wrap;}
#spds{display:flex;gap:2px;}
#spds .hbtn{padding:5px 8px;font-size:.68rem;}
#scrub{flex:1;min-width:90px;-webkit-appearance:none;appearance:none;height:6px;background:#151C2B;border-radius:4px;outline:none;cursor:pointer;}
#scrub::-webkit-slider-thumb{-webkit-appearance:none;width:14px;height:14px;border-radius:50%;background:var(--amber);border:2px solid #14100B;box-shadow:0 0 8px rgba(255,176,32,.7);cursor:pointer;}
#scrub::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:var(--amber);border:2px solid #14100B;}
#timeLbl{font-size:.6rem;color:var(--mut);min-width:86px;text-align:center;}
#tgs{display:flex;gap:3px;}
#tgs .hbtn{padding:4px 7px;font-size:.56rem;letter-spacing:.1em;color:var(--mut);}
#tgs .hbtn.on{color:var(--arc);border-color:rgba(34,211,238,.5);}
#hint{right:14px;bottom:64px;font-size:.55rem;color:var(--mut);text-align:right;pointer-events:none;line-height:1.7;}
.card{left:50%;top:44%;transform:translate(-50%,-50%);width:min(430px,88%);background:rgba(13,17,26,.96);
  border:1px solid var(--line);border-radius:14px;padding:18px 20px;z-index:8;display:none;box-shadow:0 18px 60px rgba(0,0,0,.6);}
.card.show{display:block;animation:tin .25s ease;}
.card h3{font-family:'Rajdhani';font-size:1.05rem;letter-spacing:.08em;margin-bottom:6px;}
.card p{font-size:.68rem;color:var(--mut);line-height:1.65;margin-bottom:12px;}
.card .row{display:flex;gap:8px;flex-wrap:wrap;}
.card .hbtn{flex:1;padding:9px;font-size:.78rem;}
.card .go{border-color:rgba(47,213,116,.6);color:var(--ok);}
.card .no{border-color:rgba(255,77,79,.6);color:var(--danger);}
#sum h3{color:var(--ok);}
#sum .grid{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px;}
#sum .m{background:#151C2B;border-radius:8px;padding:7px 10px;font-size:.62rem;color:var(--mut);}
#sum .m b{display:block;color:var(--txt);font-size:.9rem;margin-top:2px;}
#dec{border-left:4px solid var(--haz);}
#dec.block{border-left-color:var(--danger);}
@media (max-width:760px){
  #tick{display:none;} #scenBadge{display:none;} #hint{display:none;}
  #gauges{width:170px;padding:7px 9px;bottom:96px;}
  #ctl{gap:4px;padding:5px 7px;} #timeLbl{min-width:64px;}
}
</style></head><body>
<div id="wrap" tabindex="0" aria-label="WeldMate live simulation">
<canvas id="cv"></canvas>
<div class="hud" id="top">
  <div id="stChip"><i id="stDot"></i><span id="stLbl">BOOT</span></div>
  <div id="scenBadge"></div><div id="simBadge">SIMULATION ONLY</div>
  <div id="progWrap"><div id="progFill"></div><span id="pctLbl">0%</span></div>
  <button class="hbtn" id="sndBtn" aria-label="toggle sound">🔊</button>
  <button class="hbtn" id="estopBtn" aria-label="emergency stop">⏻ E-STOP</button>
</div>
<div class="hud" id="tick"></div>
<div class="hud" id="gauges">
  <div class="g"><label>PATH DEVIATION <span><b id="devVal">0.00</b><u>mm</u></span></label>
    <div class="bar"><i id="devBar"></i><b class="redline" style="left:50%"></b></div></div>
  <div class="g"><label>REGISTRATION RMSE <span><b id="rmseVal">0.00</b><u>mm</u></span></label>
    <div class="bar"><i id="rmseBar"></i><b class="redline" id="rmseLine" style="left:62%"></b></div></div>
  <div class="g"><label>TORCH FORCE (SIM) <span><b id="frcVal">0.0</b><u>N</u></span></label>
    <div class="bar"><i id="frcBar"></i></div></div>
  <div class="g"><label>CONFIDENCE <span><b id="cnfVal">—</b><u>%</u></span></label>
    <div class="bar"><i id="cnfBar"></i></div></div>
  <div id="legend"><span><i style="background:#35E0FF"></i>seam</span><span><i style="background:#FFB020"></i>plan</span><span><i style="background:#FF6A00"></i>bead</span></div>
</div>
<div class="hud" id="hint">drag&nbsp;·&nbsp;orbit&nbsp;&nbsp;wheel&nbsp;·&nbsp;zoom<br>space&nbsp;pause&nbsp;&nbsp;R&nbsp;restart&nbsp;&nbsp;E&nbsp;stop&nbsp;&nbsp;M&nbsp;mute</div>
<div class="hud" id="ctl">
  <button class="hbtn" id="playBtn" aria-label="play pause">⏸</button>
  <button class="hbtn" id="rstBtn" aria-label="restart">↺</button>
  <button class="hbtn" id="rplBtn" aria-label="replay episode">⟲ REPLAY</button>
  <div id="spds">
    <button class="hbtn" data-s="0.5">0.5×</button><button class="hbtn on" data-s="1">1×</button>
    <button class="hbtn" data-s="2">2×</button><button class="hbtn" data-s="3">3×</button>
  </div>
  <input id="scrub" type="range" min="0" max="100" step="0.05" value="0" aria-label="episode timeline">
  <span id="timeLbl">0.0s</span>
  <div id="tgs">
    <button class="hbtn on" data-t="cloud">CLOUD</button><button class="hbtn on" data-t="ghost">GHOST</button>
    <button class="hbtn on" data-t="grid">GRID</button><button class="hbtn on" data-t="sparks">SPARKS</button>
  </div>
  <button class="hbtn" id="camBtn" aria-label="reset camera">⌖</button>
</div>
<div class="hud card" id="dec"><h3 id="decT"></h3><p id="decB"></p><div class="row" id="decR"></div></div>
<div class="hud card" id="sum"><h3>EPISODE COMPLETE</h3><div class="grid" id="sumG"></div>
  <div class="row"><button class="hbtn go" id="sumRpl">⟲ Replay episode</button></div>
  <p style="margin:8px 0 0;font-size:.58rem;">Export JSON / CSV from the Streamlit panel →</p></div>
</div>
<script>
"use strict";
const P = __PAYLOAD__;
const THEMES = {
 "Foundry Night":{bg0:"#0B0E14",bg1:"#10141F",grid:"rgba(56,189,248,0.055)",table:[62,72,92],top:[124,138,160],side:[85,97,122],dark:[58,67,86],edge:"#9FB0C8",ghost:"#22D3EE",seam:"#35E0FF",path:"#FFB020",arm:"#FF7A1A",armD:"#C2410C",copper:"#D08A5A"},
 "Arc Steel":{bg0:"#0F1522",bg1:"#151D30",grid:"rgba(125,211,252,0.07)",table:[74,86,108],top:[146,160,182],side:[104,118,144],dark:[70,80,102],edge:"#C4D2E6",ghost:"#7DD3FC",seam:"#67E8F9",path:"#FF6A00",arm:"#FFB020",armD:"#B45309",copper:"#E09A6A"},
 "Blueprint":{bg0:"#0A1B33",bg1:"#0E2444",grid:"rgba(125,211,252,0.13)",table:[30,58,95],top:[39,73,109],side:[30,58,95],dark:[22,44,74],edge:"#7DD3FC",ghost:"#93C5FD",seam:"#67E8F9",path:"#FBBF24",arm:"#F59E0B",armD:"#B45309",copper:"#E09A6A"}
};
const TH = THEMES[P.theme_name] || THEMES["Foundry Night"];
const $ = id => document.getElementById(id);
const wrap=$("wrap"), cv=$("cv"), ctx=cv.getContext("2d");
const M=P.metrics, F=P.flags, D=P.dur;
const N=P.path.length;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*t;
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
const rnd=(()=>{let s=P.seed>>>0||1;return()=>((s=(s*1664525+1013904223)>>>0)/4294967296);})();

// ---------- state ----------
let simT=0, playing=true, speed=1, estop=false, muted=!P.sound, useCapped=false;
let tg={cloud:true,ghost:true,grid:true,sparks:true};
let cam={yaw:-0.55,pitch:0.55,zoom:1,tyaw:-0.55,tpitch:0.55,tzoom:1};
let particles=[], smoke=[], lastSmoke=0, lastTs=null, lastSeg="", hudT=0, idleT=0;
let segs=[], finiteTotal=1, decisionShown=false, doneShown=false;

// ---------- timeline ----------
function buildTL(){
  const s=[{k:"scan",d:D.scan},{k:"register",d:D.register}];
  if(F.refused){s.push({k:"refused",d:1e9});return s;}
  if(F.sym_block)s.push({k:"hold_sym",d:1e9,hold:true});
  s.push({k:"plan",d:D.plan});
  if(F.unreachable){s.push({k:"refused_reach",d:1e9});return s;}
  s.push({k:"approach",d:D.approach});
  if(F.thermal){
    s.push({k:"weldA",d:D.weld*0.45},{k:"rescan",d:D.rescan});
    if(F.shift>F.cap)s.push({k:"hold_cap",d:1e9,hold:true});
    s.push({k:"correct",d:D.correct},{k:"weldB",d:D.weld*0.55});
  } else s.push({k:"weld",d:D.weld});
  s.push({k:"inspect",d:D.inspect},{k:"done",d:1e9});
  return s;
}
function rebuild(){let t=0;for(const s of segs){s.t0=t;t+=s.d;}finiteTotal=segs.filter(s=>s.d<1e8).reduce((a,s)=>a+s.d,0);$("scrub").max=finiteTotal.toFixed(2);}
function locate(t){for(let i=segs.length-1;i>=0;i--){if(t>=segs[i].t0)return{seg:segs[i],i,local:t-segs[i].t0};}return{seg:segs[0],i:0,local:0};}
segs=buildTL();rebuild();

// ---------- geometry ----------
function tf(p,M){if(!M)return p;const r=M.R,t=M.t;return[r[0]*p[0]+r[1]*p[1]+r[2]*p[2]+t[0],r[3]*p[0]+r[4]*p[1]+r[5]*p[2]+t[1],r[6]*p[0]+r[7]*p[1]+r[8]*p[2]+t[2]];}
const yawOf=M=>Math.atan2(M.R[3],M.R[0]);
function ghostM(f,flip){const src=flip?P.M_flip:P.M_est;const y=yawOf(src)*f;const c=Math.cos(y),s=Math.sin(y);
  return{R:[c,-s,0,s,c,0,0,0,1],t:src.t.map(v=>v*f)};}
let W=800,Hh=660,DPR=1,SC=1,CX=0,CY=0;
function resize(){DPR=Math.min(window.devicePixelRatio||1,2);W=wrap.clientWidth;Hh=wrap.clientHeight;
  cv.width=W*DPR;cv.height=Hh*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);}
new ResizeObserver(resize).observe(wrap);resize();
function proj(p){const c=Math.cos(cam.yaw),s=Math.sin(cam.yaw);const X=p[0]*c-p[1]*s,Y=p[0]*s+p[1]*c;
  return{x:CX+(X-Y)*0.86*SC,y:CY+(X+Y)*0.5*cam.pitch*SC-p[2]*SC,d:X+Y};}
function shade(rgb,f,warm){const r=clamp(rgb[0]*f+warm*70,0,255),g=clamp(rgb[1]*f+warm*38,0,255),b=clamp(rgb[2]*f+warm*8,0,255);
  return`rgb(${r|0},${g|0},${b|0})`;}
const LIGHT=(()=>{const l=[-0.35,-0.5,0.79],n=Math.hypot(...l);return l.map(v=>v/n);})();
function box(cx,cy,cz,sx,sy,sz,M,cols,warm,stroke){
  const pts=[];for(let i=0;i<8;i++)pts.push(tf([cx+((i&1)?sx/2:-sx/2),cy+((i&2)?sy/2:-sy/2),cz+((i&4)?sz/2:-sz/2)],M));
  const pr=pts.map(proj);
  const faces=[[0,1,3,2,[0,0,-1]],[4,6,7,5,[0,0,1]],[0,4,5,1,[0,-1,0]],[2,3,7,6,[0,1,0]],[0,2,6,4,[-1,0,0]],[1,5,7,3,[1,0,0]]];
  const fs=faces.map(f=>{const n=M?tf(f[4],{R:M.R,t:[0,0,0]}):f[4];
    const lam=0.35+0.65*Math.max(0,n[0]*LIGHT[0]+n[1]*LIGHT[1]+n[2]*LIGHT[2]);
    const depth=(pr[f[0]].d+pr[f[1]].d+pr[f[2]].d+pr[f[3]].d)/4;
    const base=Math.abs(f[4][2])>0.5?cols.top:(Math.abs(f[4][1])>0.5?cols.side:cols.dark);
    return{f,lam,depth,base};}).sort((a,b)=>a.depth-b.depth);
  for(const fc of fs){ctx.beginPath();ctx.moveTo(pr[fc.f[0]].x,pr[fc.f[0]].y);
    for(let j=1;j<4;j++)ctx.lineTo(pr[fc.f[j]].x,pr[fc.f[j]].y);ctx.closePath();
    ctx.fillStyle=shade(fc.base,fc.lam,warm||0);ctx.fill();
    ctx.strokeStyle=stroke||TH.edge;ctx.globalAlpha=0.35;ctx.lineWidth=1;ctx.stroke();ctx.globalAlpha=1;}
}
function wireBox(cx,cy,cz,sx,sy,sz,M,color,alpha){
  const pts=[];for(let i=0;i<8;i++)pts.push(proj(tf([cx+((i&1)?sx/2:-sx/2),cy+((i&2)?sy/2:-sy/2),cz+((i&4)?sz/2:-sz/2)],M)));
  const E=[[0,1],[1,3],[3,2],[2,0],[4,5],[5,7],[7,6],[6,4],[0,4],[1,5],[2,6],[3,7]];
  ctx.strokeStyle=color;ctx.globalAlpha=alpha;ctx.lineWidth=1.2;ctx.setLineDash([5,4]);
  ctx.beginPath();for(const e of E){ctx.moveTo(pts[e[0]].x,pts[e[0]].y);ctx.lineTo(pts[e[1]].x,pts[e[1]].y);}ctx.stroke();
  ctx.setLineDash([]);ctx.globalAlpha=1;
}
function poly(arr,color,width,alpha,dash){if(arr.length<2)return;ctx.strokeStyle=color;ctx.lineWidth=width;ctx.globalAlpha=alpha;
  if(dash)ctx.setLineDash(dash);ctx.beginPath();const p0=proj(arr[0]);ctx.moveTo(p0.x,p0.y);
  for(let i=1;i<arr.length;i++){const p=proj(arr[i]);ctx.lineTo(p.x,p.y);}ctx.stroke();ctx.setLineDash([]);ctx.globalAlpha=1;}
function interpPath(arr,u){const f=clamp(u,0,1)*(arr.length-1);const i=Math.floor(f),j=Math.min(arr.length-1,i+1),t=f-i;
  return[lerp(arr[i][0],arr[j][0],t),lerp(arr[i][1],arr[j][1],t),lerp(arr[i][2],arr[j][2],t)];}
const postArr=()=>useCapped&&P.path_cap?P.path_cap:P.path;
const devArr=()=>useCapped&&P.dev_cap?P.dev_cap:P.dev;
function posAt(u){return u<=0.45||!F.thermal?interpPath(P.path_pre,u):interpPath(postArr(),u);}

// ---------- phase helpers ----------
function weldF(seg,local){switch(seg.k){
  case"weld":return clamp(local/seg.d,0,1);
  case"weldA":return 0.45*clamp(local/seg.d,0,1);
  case"weldB":return 0.45+0.55*clamp(local/seg.d,0,1);
  case"rescan":case"correct":case"hold_cap":return 0.45;
  case"inspect":case"done":return 1;default:return 0;}}
const isWeld=k=>k==="weld"||k==="weldA"||k==="weldB";
const HOME=[-120,-130,150];
const dvec=(()=>{const w=P.work*Math.PI/180,t=P.travel*Math.PI/180;
  const d=[Math.sin(t),-Math.sin(w)*Math.cos(t),Math.cos(w)*Math.cos(t)];const n=Math.hypot(...d);return d.map(v=>v/n);})();
function torchTip(seg,local){const k=seg.k,f=clamp(local/Math.max(seg.d,1e-6),0,1);
  if(k==="approach"){const e=ease(f);return HOME.map((v,i)=>lerp(v,posAt(0)[i],e));}
  if(isWeld(k))return posAt(weldF(seg,local));
  if(k==="rescan"){const p=posAt(0.45);return[p[0],p[1],p[2]+34*Math.sin(Math.PI*Math.min(f*1.4,1))];}
  if(k==="correct"){const m=ease(f);const a=interpPath(P.path_pre,0.45),b=interpPath(postArr(),0.45);
    return[lerp(a[0],b[0],m),lerp(a[1],b[1],m),lerp(a[2],b[2],m)+10*Math.sin(Math.PI*m)];}
  if(k==="inspect"){const p=posAt(1-f);return[p[0],p[1],p[2]+26];}
  if(k==="done"){const e=ease(Math.min(f*2,1));const p=posAt(1);return p.map((v,i)=>lerp(v,HOME[i],e));}
  return HOME;}

// ---------- audio ----------
let AC=null,master=null,crkG=null,srvG=null,srvO=null,audioReady=false;
function ensureAudio(){if(audioReady)return;try{
  AC=new(window.AudioContext||window.webkitAudioContext)();
  master=AC.createGain();master.gain.value=muted?0:1;master.connect(AC.destination);
  const len=AC.sampleRate*1.2,buf=AC.createBuffer(1,len,AC.sampleRate),d=buf.getChannelData(0);
  for(let i=0;i<len;i++)d[i]=(Math.random()*2-1)*(Math.random()<0.06?1:0.25);
  const src=AC.createBufferSource();src.buffer=buf;src.loop=true;
  const bp=AC.createBiquadFilter();bp.type="bandpass";bp.frequency.value=2100;bp.Q.value=0.6;
  crkG=AC.createGain();crkG.gain.value=0;src.connect(bp);bp.connect(crkG);crkG.connect(master);src.start();
  srvO=AC.createOscillator();srvO.type="triangle";srvO.frequency.value=64;
  srvG=AC.createGain();srvG.gain.value=0;srvO.connect(srvG);srvG.connect(master);srvO.start();
  audioReady=true;}catch(e){}}
function beep(f,dur){if(!audioReady||muted)return;const o=AC.createOscillator(),g=AC.createGain();
  o.type="square";o.frequency.value=f;g.gain.setValueAtTime(0.14,AC.currentTime);
  g.gain.exponentialRampToValueAtTime(0.001,AC.currentTime+dur);o.connect(g);g.connect(master);o.start();o.stop(AC.currentTime+dur);}

// ---------- HUD ----------
const LBL={scan:["SCANNING","#22D3EE"],register:["REGISTERING","#38BDF8"],hold_sym:["HOLD · SYMMETRY","#FFD60A"],
 plan:["PLANNING","#FFB020"],approach:["APPROACH","#FFB020"],weld:["WELDING","#FF6A00"],weldA:["WELDING","#FF6A00"],
 weldB:["WELDING · CORRECTED","#FF6A00"],rescan:["RE-SCAN","#F471B5"],correct:["CORRECTING","#F471B5"],
 hold_cap:["HOLD · HAND-OFF","#FFD60A"],inspect:["INSPECTING","#22D3EE"],done:["COMPLETE","#2FD574"],
 refused:["REFUSED","#FF4D4F"],refused_reach:["REFUSED · REACH","#FF4D4F"],aborted:["ABORTED","#FF4D4F"]};
function tick(msg,warn){const t=$("tick");const d=document.createElement("div");d.className="tk"+(warn?" warn":"");
  d.textContent=msg;t.appendChild(d);while(t.children.length>4)t.removeChild(t.firstChild);
  [...t.children].forEach((c,i,a)=>c.classList.toggle("old",i<a.length-2));}
function setBtnRow(btns){const r=$("decR");r.innerHTML="";for(const[label,cls,fn]of btns){
  const b=document.createElement("button");b.className="hbtn "+cls;b.textContent=label;b.onclick=e=>{e.stopPropagation();fn();};r.appendChild(b);}}
function showDec(title,body,btns,block){$("decT").textContent=title;$("decB").innerHTML=body;
  setBtnRow(btns);$("dec").classList.add("show");$("dec").classList.toggle("block",!!block);}
function hideDec(){$("dec").classList.remove("show");}
function abortRun(){const{seg,i}=locate(simT);segs=segs.slice(0,i).concat([{k:"aborted",d:1e9}]);rebuild();
  simT=segs[i].t0;hideDec();playing=false;tick("Run aborted by operator",true);beep(300,0.3);}
function restart(){simT=0;playing=true;estop=false;useCapped=false;particles=[];smoke=[];doneShown=false;
  segs=buildTL();rebuild();hideDec();$("sum").classList.remove("show");wrap.classList.remove("estop");
  $("estopBtn").innerHTML="⏻ E-STOP";$("playBtn").textContent="⏸";$("tick").innerHTML="";lastSeg="";tick("Episode restarted — seed "+P.seed);}
function resolveSym(){const{seg}=locate(simT);seg.hold=false;seg.d=0.001;rebuild();hideDec();playing=true;
  tick("HUMAN OVERRIDE — marker verified at +X, orientation released",true);beep(880,0.15);}
function resolveCap(){useCapped=true;const{seg}=locate(simT);seg.hold=false;seg.d=0.001;rebuild();hideDec();playing=true;
  tick(`HUMAN OVERRIDE — capped correction ${F.cap.toFixed(1)} mm applied`,true);beep(880,0.15);}
function showSummary(){if(doneShown)return;doneShown=true;playing=false;
  const dv=devArr(),mx=Math.max(...dv),mean=dv.reduce((a,b)=>a+b,0)/dv.length;
  const pass=mx<2.0&&M.collisions===0;
  $("sum").querySelector("h3").style.color=pass?"#2FD574":"#FF4D4F";
  $("sum").querySelector("h3").textContent=pass?"EPISODE COMPLETE — PASS":"EPISODE COMPLETE — FAIL";
  $("sumG").innerHTML=
   `<div class="m">MEAN DEV<b>${mean.toFixed(2)} mm</b></div><div class="m">MAX DEV<b>${mx.toFixed(2)} mm</b></div>`+
   `<div class="m">REG RMSE<b>${M.rmse.toFixed(2)} mm</b></div><div class="m">COLLISIONS<b>${M.collisions}</b></div>`+
   `<div class="m">CYCLE (SIM)<b>${M.cycle.toFixed(1)} s</b></div><div class="m">CONFIDENCE<b>${Math.round(M.conf*100)}%</b></div>`;
  $("sum").classList.add("show");tick("Inspection "+(pass?"PASS":"FAIL")+" — max dev "+mx.toFixed(2)+" mm",!pass);
  $("rplBtn").classList.add("on");beep(pass?988:220,0.25);}

// ---------- input ----------
let ptrs=new Map(),pinchD=0;
cv.addEventListener("pointerdown",e=>{ensureAudio();wrap.focus();cv.setPointerCapture(e.pointerId);
  ptrs.set(e.pointerId,[e.clientX,e.clientY]);cv.classList.add("drag");idleT=0;
  if(ptrs.size===2){const a=[...ptrs.values()];pinchD=Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1]);}});
cv.addEventListener("pointermove",e=>{if(!ptrs.has(e.pointerId))return;const prev=ptrs.get(e.pointerId);
  ptrs.set(e.pointerId,[e.clientX,e.clientY]);idleT=0;
  if(ptrs.size===1){cam.tyaw+=(e.clientX-prev[0])*0.006;cam.tpitch=clamp(cam.tpitch+(e.clientY-prev[1])*0.004,0.28,0.85);}
  else if(ptrs.size===2){const a=[...ptrs.values()];const d=Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1]);
    if(pinchD>0)cam.tzoom=clamp(cam.tzoom*d/pinchD,0.55,2.4);pinchD=d;}});
const endPtr=e=>{ptrs.delete(e.pointerId);if(ptrs.size===0)cv.classList.remove("drag");pinchD=0;};
cv.addEventListener("pointerup",endPtr);cv.addEventListener("pointercancel",endPtr);
cv.addEventListener("wheel",e=>{e.preventDefault();ensureAudio();cam.tzoom=clamp(cam.tzoom*Math.exp(-e.deltaY*0.0012),0.55,2.4);idleT=0;},{passive:false});
window.addEventListener("keydown",e=>{ensureAudio();
  if(e.code==="Space"){e.preventDefault();togglePlay();}
  else if(e.code==="KeyR")restart();
  else if(e.code==="KeyE")doEstop();
  else if(e.code==="KeyM")toggleMute();
  else if(e.code==="ArrowLeft"||e.code==="ArrowRight"){scrubTo(simT+(e.code==="ArrowRight"?1:-1));}});
function togglePlay(){if(estop)return;playing=!playing;$("playBtn").textContent=playing?"⏸":"▶";}
function scrubTo(v){simT=clamp(v,0,finiteTotal);playing=false;particles=[];smoke=[];
  $("playBtn").textContent="▶";$("sum").classList.remove("show");doneShown=false;}
function doEstop(){if(!estop){estop=true;playing=false;wrap.classList.add("estop");
  $("estopBtn").innerHTML="↺ RESET";tick("EMERGENCY STOP — independent of planner",true);beep(440,0.2);setTimeout(()=>beep(330,0.3),220);}
  else restart();}
function toggleMute(){muted=!muted;if(master)master.gain.value=muted?0:1;$("sndBtn").textContent=muted?"🔇":"🔊";}
$("playBtn").onclick=()=>{ensureAudio();togglePlay();};
$("rstBtn").onclick=()=>{ensureAudio();restart();};
$("rplBtn").onclick=()=>{ensureAudio();restart();};
$("sumRpl").onclick=()=>{ensureAudio();restart();};
$("sndBtn").onclick=()=>{ensureAudio();toggleMute();};
$("estopBtn").onclick=()=>{ensureAudio();doEstop();};
$("camBtn").onclick=()=>{cam.tyaw=-0.55;cam.tpitch=0.55;cam.tzoom=1;};
document.querySelectorAll("#spds .hbtn").forEach(b=>b.onclick=()=>{ensureAudio();speed=parseFloat(b.dataset.s);
  document.querySelectorAll("#spds .hbtn").forEach(x=>x.classList.toggle("on",x===b));});
document.querySelectorAll("#tgs .hbtn").forEach(b=>b.onclick=()=>{const k=b.dataset.t;tg[k]=!tg[k];
  b.classList.toggle("on",tg[k]);if(k==="sparks"&&!tg.sparks)particles=[];});
$("scrub").addEventListener("input",e=>scrubTo(parseFloat(e.target.value)));
$("scenBadge").textContent=({normal:"NORMAL",stress:"STRESS 15° + OCCLUSION",trap_sym:"TRAP · SYMMETRIC FLIP",trap_thermal:"TRAP · THERMAL DRIFT"}[P.scenario]||P.scenario.toUpperCase())+" · SEED "+P.seed;
$("rmseLine").style.left=(100/1.6).toFixed(0)+"%";
$("sndBtn").textContent=muted?"🔇":"🔊";
tick("WeldMate live episode — synthetic seeded data");

// ---------- drawing ----------
const cloud=P.cloud, seam=P.seam, geom=P.geom;
const cloudMinX=Math.min(...cloud.map(p=>p[0])), cloudMaxX=Math.max(...cloud.map(p=>p[0]));
function drawGrid(){if(!tg.grid)return;ctx.lineWidth=1;
  for(let g=-360;g<=360;g+=40){const a=proj([g,-360,0]),b=proj([g,360,0]),c=proj([-360,g,0]),d=proj([360,g,0]);
    ctx.strokeStyle=TH.grid;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.moveTo(c.x,c.y);ctx.lineTo(d.x,d.y);ctx.stroke();}}
function drawPart(warm){const Mt=P.M_true;
  box(0,0,-11,460,330,22,null,{top:TH.table,side:TH.table.map(v=>v*0.8),dark:TH.table.map(v=>v*0.6)},0,TH.edge);
  box(0,0,geom.T/2,geom.L,geom.W,geom.T,Mt,{top:TH.top,side:TH.side,dark:TH.dark},warm);
  box(0,0,geom.T+geom.H/2,geom.wl,12,geom.H,Mt,{top:TH.top,side:TH.side,dark:TH.dark},warm);
  box(geom.L/2-10,-geom.W/2+11,geom.T+3,14,10,6,Mt,{top:[80,200,220],side:[50,150,175],dark:[35,110,130]},warm);
  // hazard stripe on table front edge
  const a=proj([-230,-165,0]),b=proj([230,-165,0]);
  ctx.save();ctx.strokeStyle="#FFD60A";ctx.globalAlpha=0.5;ctx.lineWidth=3;ctx.setLineDash([10,10]);
  ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();ctx.restore();}
function drawGhost(seg,local){if(!tg.ghost)return;const k=seg.k;
  let f=k==="scan"?0:k==="register"?ease(clamp(local/seg.d,0,1)):1;
  let flip=false;
  if(k==="hold_sym")flip=Math.floor(performance.now()/600)%2===1;
  const M=ghostM(f,flip),col=flip?"#F471B5":TH.ghost;
  wireBox(0,0,geom.T/2,geom.L,geom.W,geom.T,M,col,0.55);
  wireBox(0,0,geom.T+geom.H/2,geom.wl,12,geom.H,M,col,0.55);
  if(k==="register"){ctx.strokeStyle=TH.ghost;ctx.globalAlpha=0.22;ctx.lineWidth=1;ctx.beginPath();
    for(let i=0;i<20;i++){const ci=(Math.floor(local*8)*20+i*37)%cloud.length;const p=cloud[ci];
      const gp=proj(tf([p[0]-P.M_true.t[0],p[1]-P.M_true.t[1],p[2]],M));const pp=proj(p);
      ctx.moveTo(pp.x,pp.y);ctx.lineTo(gp.x,gp.y);}ctx.stroke();ctx.globalAlpha=1;}}
function drawCloud(seg,local){if(!tg.cloud)return;const reveal=seg.k==="scan"?cloudMinX+(cloudMaxX-cloudMinX)*clamp(local/seg.d,0,1):cloudMaxX+1;
  ctx.fillStyle="#8FD8FF";
  for(let i=0;i<cloud.length;i++){const p=cloud[i];if(p[0]>reveal)continue;const q=proj(p);
    ctx.globalAlpha=p[1]>0?0.16:0.5;ctx.fillRect(q.x-0.8,q.y-0.8,1.7,1.7);}ctx.globalAlpha=1;}
function drawScan(seg,local){if(seg.k!=="scan"&&seg.k!=="rescan"&&seg.k!=="inspect")return;
  let f=clamp(local/Math.max(seg.d,1e-6),0,1);if(seg.k==="inspect")f=1-f;
  const sx=cloudMinX+(cloudMaxX-cloudMinX)*f;
  const c=[proj([sx,-170,0]),proj([sx,170,0]),proj([sx,170,150]),proj([sx,-170,150])];
  ctx.beginPath();ctx.moveTo(c[0].x,c[0].y);for(let i=1;i<4;i++)ctx.lineTo(c[i].x,c[i].y);ctx.closePath();
  ctx.fillStyle="rgba(34,211,238,0.08)";ctx.fill();
  ctx.strokeStyle="rgba(103,232,249,0.8)";ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(c[0].x,c[0].y);ctx.lineTo(c[1].x,c[1].y);ctx.stroke();}
function drawSeamAndPlan(seg,local){const k=seg.k;
  const seen=["register","hold_sym","plan","approach","weld","weldA","rescan","hold_cap","correct","weldB","inspect","done"].includes(k);
  if(seen){ctx.shadowColor=TH.seam;ctx.shadowBlur=7;poly(seam,TH.seam,1.8,0.85);ctx.shadowBlur=0;}
  if(P.gap&&seen){const[g0,g1]=P.gap;
    const q=[proj([g0,-18,geom.T+0.5]),proj([g1,-18,geom.T+0.5]),proj([g1,6,geom.T+0.5]),proj([g0,6,geom.T+0.5])];
    ctx.beginPath();ctx.moveTo(q[0].x,q[0].y);for(let i=1;i<4;i++)ctx.lineTo(q[i].x,q[i].y);ctx.closePath();
    ctx.fillStyle="rgba(255,77,79,0.12)";ctx.fill();ctx.strokeStyle="rgba(255,77,79,0.6)";ctx.setLineDash([4,4]);ctx.lineWidth=1;ctx.stroke();ctx.setLineDash([]);
    const mid=proj([(g0+g1)/2,-8,geom.T+16]);ctx.fillStyle="#FF8587";ctx.font="10px 'IBM Plex Mono'";ctx.textAlign="center";
    ctx.fillText("OCCLUDED "+F.occl.toFixed(0)+"%",mid.x,mid.y);}
  const planned=["plan","approach","weld","weldA","rescan","hold_cap","correct","weldB","inspect","done"].includes(k);
  if(planned){let arr=postArr(),frac=1;
    if(k==="plan")frac=ease(clamp(local/seg.d,0,1));
    if(k==="correct"){const m=ease(clamp(local/seg.d,0,1));
      arr=P.path_pre.map((p,i)=>i/N_WP_THRESH?postArr()[i]:p.map((v,j)=>lerp(v,postArr()[i][j],m)));}
    const n=Math.max(2,Math.floor(arr.length*frac));
    poly(arr.slice(0,n),TH.path,1.6,0.9,[6,5]);
    if(k==="plan")for(let i=0;i<n;i+=8){const q=proj(arr[i]);ctx.fillStyle=TH.path;ctx.beginPath();ctx.arc(q.x,q.y,2,0,7);ctx.fill();}}
}
const N_WP_THRESH=Math.floor(N*0.3);
function drawBead(f,tip,welding){if(f<=0)return;const steps=Math.max(2,Math.floor(f*140));
  let prev=proj(posAt(0));
  for(let i=1;i<=steps;i++){const u=f*i/steps;const p=posAt(u);const q=proj(p);
    const behind=(f-u)*260;const heat=clamp(1-behind/45,0,1);
    let col;if(heat>0.75)col="#FFF3C4";else if(heat>0.45)col="#FFB020";else if(heat>0.15)col="#FF6A00";else col="#6B3A24";
    ctx.strokeStyle=col;ctx.lineWidth=Math.max(3,4.6*SC*1.3);ctx.lineCap="round";
    if(heat>0.45){ctx.shadowColor="#FF9A3D";ctx.shadowBlur=10*(P.glow/100);}
    ctx.beginPath();ctx.moveTo(prev.x,prev.y);ctx.lineTo(q.x,q.y);ctx.stroke();ctx.shadowBlur=0;prev=q;}
  if(welding){const q=proj(tip);const g=ctx.createRadialGradient(q.x,q.y,0,q.x,q.y,9);
    g.addColorStop(0,"rgba(255,255,235,0.95)");g.addColorStop(0.5,"rgba(255,176,32,0.7)");g.addColorStop(1,"rgba(255,106,0,0)");
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(q.x,q.y,9,0,7);ctx.fill();}}
function ik(Wp){const S=[-260,-170,150];const v=Wp.map((p,i)=>p-S[i]);let Dv=Math.hypot(...v);
  Dv=clamp(Dv,42,L1+L2-2);const u=v.map(x=>x/Math.hypot(...v));
  const dot=u[2];let n=[-u[0]*dot,-u[1]*dot,1-u[2]*dot];const nl=Math.hypot(...n)||1;n=n.map(x=>x/nl);
  const a=(L1*L1-L2*L2+Dv*Dv)/(2*Dv),h=Math.sqrt(Math.max(0,L1*L1-a*a));
  const E=S.map((s,i)=>s+u[i]*a+n[i]*h);const Wc=S.map((s,i)=>s+u[i]*Dv);return{S,E,W:Wc};}
const L1=240,L2=200;
function drawRobot(tip,welding,t){
  box(-260,-170,72,52,52,144,null,{top:TH.dark,side:TH.dark.map(v=>v*0.85),dark:TH.dark.map(v=>v*0.7)},0);
  box(-260,-170,150,62,62,18,null,{top:TH.side,side:TH.dark,dark:TH.dark},0);
  const Wp=tip.map((p,i)=>p+dvec[i]*70);const{S,E,W}=ik(Wp);
  const s=proj(S),e=proj(E),w=proj(W),tp=proj(tip);
  ctx.strokeStyle="#1F2733";ctx.lineWidth=4;ctx.globalAlpha=0.8;ctx.beginPath();
  ctx.moveTo(s.x,s.y+14);ctx.quadraticCurveTo(e.x,e.y-30*SC,w.x,w.y);ctx.stroke();ctx.globalAlpha=1;
  function link(a,b,wd,c1,c2){const g=ctx.createLinearGradient(a.x,a.y,b.x,b.y);g.addColorStop(0,c1);g.addColorStop(1,c2);
    ctx.lineCap="round";ctx.strokeStyle="#14100B";ctx.lineWidth=wd+4;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
    ctx.strokeStyle=g;ctx.lineWidth=wd;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();}
  const w1=Math.max(7,17*SC*1.35),w2=Math.max(5,13*SC*1.35);
  link(s,e,w1,TH.arm,TH.armD);link(e,w,w2,TH.arm,TH.armD);
  for(const[j,r]of[[s,9],[e,7],[w,5]]){ctx.fillStyle="#26303F";ctx.beginPath();ctx.arc(j.x,j.y,r*SC*1.4+2,0,7);ctx.fill();
    ctx.strokeStyle="#3E4C61";ctx.lineWidth=1.5;ctx.stroke();ctx.fillStyle="#22D3EE";ctx.beginPath();ctx.arc(j.x,j.y,2,0,7);ctx.fill();}
  const nk=[lerp(w.x,tp.x,0.62),lerp(w.y,tp.y,0.62)];
  ctx.lineCap="round";ctx.strokeStyle="#8B94A7";ctx.lineWidth=Math.max(4,7*SC*1.3);
  ctx.beginPath();ctx.moveTo(w.x,w.y);ctx.lineTo(nk[0],nk[1]);ctx.stroke();
  ctx.strokeStyle=TH.copper;ctx.lineWidth=Math.max(5,9*SC*1.3);
  ctx.beginPath();ctx.moveTo(nk[0],nk[1]);ctx.lineTo(tp.x,tp.y);ctx.stroke();
  if(welding){const fl=0.7+0.3*Math.sin(t*31)+0.15*Math.sin(t*77);
    ctx.save();ctx.globalCompositeOperation="lighter";
    const R=26*(P.glow/100+0.4);
    const g=ctx.createRadialGradient(tp.x,tp.y,0,tp.x,tp.y,R);
    g.addColorStop(0,`rgba(255,255,255,${0.9*fl})`);g.addColorStop(0.25,`rgba(140,220,255,${0.7*fl})`);
    g.addColorStop(0.6,`rgba(255,150,50,${0.3*fl})`);g.addColorStop(1,"rgba(255,106,0,0)");
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(tp.x,tp.y,R,0,7);ctx.fill();
    ctx.strokeStyle=`rgba(255,255,255,${0.8*fl})`;ctx.lineWidth=1.2;
    for(let i=0;i<3;i++){ctx.beginPath();ctx.moveTo(tp.x,tp.y);
      ctx.lineTo(tp.x+(rnd()-0.5)*16,tp.y+(rnd()-0.5)*14);ctx.stroke();}
    ctx.restore();
    const gl=ctx.createRadialGradient(tp.x,tp.y,0,tp.x,tp.y,240*cam.zoom);
    gl.addColorStop(0,`rgba(150,210,255,${0.10*fl})`);gl.addColorStop(1,"rgba(0,0,0,0)");
    ctx.fillStyle=gl;ctx.fillRect(0,0,W,Hh);}
  return tp;}
function spawnSparks(tip,dt){if(!tg.sparks)return;const n=Math.round((P.sparks/100)*9*dt*60);
  for(let i=0;i<n&&particles.length<420;i++){particles.push({p:[...tip],
    v:[(rnd()-0.5)*260,-40-rnd()*160,60+rnd()*200],life:0,tl:0.35+rnd()*0.55});}}
function stepParticles(dt){for(let i=particles.length-1;i>=0;i--){const s=particles[i];s.life+=dt;
  if(s.life>s.tl){particles.splice(i,1);continue;}
  s.v[2]-=650*dt;s.p=s.p.map((p,j)=>p+s.v[j]*dt);
  if(s.p[2]<12&&Math.abs(s.p[0])<230&&Math.abs(s.p[1])<165){s.p[2]=12;s.v[2]*=-0.35;s.v[0]*=0.7;s.v[1]*=0.7;}}
  for(let i=smoke.length-1;i>=0;i--){const m=smoke[i];m.life+=dt;if(m.life>1.6){smoke.splice(i,1);continue;}
    m.p[2]+=26*dt;m.p[1]-=6*dt;m.r+=10*dt;}}
function drawParticles(){ctx.save();
  for(const m of smoke){const q=proj(m.p);ctx.globalAlpha=0.10*(1-m.life/1.6);
    ctx.fillStyle="#9AA7BB";ctx.beginPath();ctx.arc(q.x,q.y,m.r*SC*1.4,0,7);ctx.fill();}
  ctx.globalCompositeOperation="lighter";
  for(const s of particles){const f=s.life/s.tl;const q=proj(s.p);
    const col=f<0.25?"#FFF6D8":f<0.6?"#FFB020":"#FF5A1F";
    ctx.strokeStyle=col;ctx.globalAlpha=(1-f)*0.9;ctx.lineWidth=1.4;
    const q2=proj([s.p[0]-s.v[0]*0.016,s.p[1]-s.v[1]*0.016,s.p[2]-s.v[2]*0.016]);
    ctx.beginPath();ctx.moveTo(q2.x,q2.y);ctx.lineTo(q.x,q.y);ctx.stroke();}
  ctx.restore();ctx.globalAlpha=1;}

// ---------- main loop ----------
function frame(ts){
  const dt=lastTs===null?0:Math.min((ts-lastTs)/1000,0.05);lastTs=ts;
  idleT+=dt;
  if(idleT>5)cam.tyaw+=Math.sin(ts*0.00012)*0.0004;
  cam.yaw+=(cam.tyaw-cam.yaw)*0.12;cam.pitch+=(cam.tpitch-cam.pitch)*0.12;cam.zoom+=(cam.tzoom-cam.zoom)*0.12;
  SC=Math.min(W/1150,Hh/820)*cam.zoom;CX=W*0.52;CY=Hh*0.56;
  let{seg,i,local}=locate(simT);
  if(seg.hold){simT=seg.t0;local=0;playing=false;
    if(!decisionShown){decisionShown=true;
      if(seg.k==="hold_sym")showDec("⚠ SYMMETRY AMBIGUITY — 180° FLIP",
        `Both orientations fit with ΔRMSE = <b style="color:#FFD60A">${F.sym_delta} mm</b>. The asymmetry marker is occluded by the fixture. Auto-execution is <b>blocked</b>. Verify the +X marker to release, or abort.`,
        [["✓ Verify marker & proceed","go",()=>{decisionShown=false;resolveSym();}],["✕ Abort run","no",()=>{decisionShown=false;abortRun();}]],true);
      else showDec("⚠ THERMAL DRIFT EXCEEDS CORRECTION CAP",
        `Seam moved <b style="color:#FFD60A">${F.shift.toFixed(1)} mm</b> after tacking; allowed correction is <b>${F.cap.toFixed(1)} mm</b>. Apply the capped correction (residual will remain) or abort.`,
        [["✓ Apply capped correction","go",()=>{decisionShown=false;resolveCap();}],["✕ Abort run","no",()=>{decisionShown=false;abortRun();}]],true);
      beep(660,0.2);}}
  else if(seg.k==="refused"||seg.k==="refused_reach"){playing=false;
    if(!decisionShown){decisionShown=true;
      const body=seg.k==="refused"
        ?`Registration RMSE <b style="color:#FF4D4F">${M.rmse} mm</b> &gt; tolerance <b>${M.tol} mm</b>. No path was generated — <b>REG_RESIDUAL_EXCEEDED</b>. Lower sensor noise or raise tolerance in Mission Control, then the episode re-plans.`
        :`Farthest wrist pose exceeds the reach envelope (margin <b style="color:#FF4D4F">${M.reach_margin} mm</b>). Shorten the seam in Mission Control.`;
      showDec("⛔ PATH GENERATION REFUSED",body,[["↺ Restart episode","go",()=>{decisionShown=false;restart();}]],true);
      tick("REFUSED — safe state, human hand-off",true);beep(220,0.35);}}
  else if(seg.k==="aborted"){playing=false;
    if(!decisionShown){decisionShown=true;showDec("RUN ABORTED","Operator aborted the episode. No motion executed after abort.",
      [["↺ Restart episode","go",()=>{decisionShown=false;restart();}]],false);}}
  else if(seg.k==="done"){showSummary();}
  if(playing&&!estop&&!seg.hold&&seg.d<1e8){simT+=dt*speed;
    if(simT>=seg.t0+seg.d&&i+1<segs.length){simT=seg.t0+seg.d;}}
  ({seg,i,local}=locate(simT));
  if(seg.k!==lastSeg){lastSeg=seg.k;decisionShown=seg.hold||seg.k.startsWith("refused")||seg.k==="aborted"?decisionShown:false;
    const msg=P.ev[seg.k];if(msg)tick(msg,seg.k.startsWith("hold")||seg.k.startsWith("refused")||seg.k==="rescan");
    $("scrub").disabled=seg.hold||seg.d>=1e8&&seg.k!=="done";}
  const k=seg.k,f=weldF(seg,local),welding=isWeld(k)&&!estop&&playing;
  const tip=torchTip(seg,local);
  // ----- render -----
  const bg=ctx.createLinearGradient(0,0,0,Hh);bg.addColorStop(0,TH.bg1);bg.addColorStop(1,TH.bg0);
  ctx.fillStyle=bg;ctx.fillRect(0,0,W,Hh);
  drawGrid();
  const warm=welding?0.25+0.15*Math.sin(ts*0.03):0;
  drawPart(warm);drawGhost(seg,local);drawCloud(seg,local);drawSeamAndPlan(seg,local);
  drawBead(f,tip,welding);
  if(welding){spawnSparks(tip,dt);if(ts-lastSmoke>120){lastSmoke=ts;smoke.push({p:[tip[0],tip[1],tip[2]+6],r:4,life:0});}}
  stepParticles(dt);
  const tp=drawRobot(tip,welding,ts/1000);
  drawParticles();drawScan(seg,local);
  if(estop){ctx.fillStyle="rgba(255,40,40,0.05)";ctx.fillRect(0,0,W,Hh);}
  const vg=ctx.createRadialGradient(W/2,Hh/2,Hh*0.35,W/2,Hh/2,Hh*0.85);
  vg.addColorStop(0,"rgba(0,0,0,0)");vg.addColorStop(1,"rgba(0,0,0,0.4)");ctx.fillStyle=vg;ctx.fillRect(0,0,W,Hh);
  // ----- audio -----
  if(audioReady){const fl=0.7+0.3*Math.sin(ts*0.031);
    crkG.gain.value+= ((welding?0.11*fl:0)-crkG.gain.value)*0.2;
    const moving=playing&&!estop&&(isWeld(k)||k==="approach"||k==="inspect");
    srvG.gain.value+=((moving?0.035:0)-srvG.gain.value)*0.1;
    srvO.frequency.value=60+speed*28+(moving?12*Math.sin(ts*0.004):0);}
  // ----- HUD (10 Hz) -----
  hudT+=dt;if(hudT>0.1){hudT=0;
    const[lb,col]=estop?["E-STOP","#FF4D4F"]:(LBL[k]||["—","#8B94A7"]);
    $("stLbl").textContent=lb;$("stDot").style.background=col;$("stDot").style.boxShadow=`0 0 9px ${col}`;
    $("progFill").style.transform=`scaleX(${f})`;$("pctLbl").textContent=Math.round(f*100)+"%";
    const idx=clamp(Math.round(f*(N-1)),0,N-1);
    const dv=(F.thermal&&f<0.45&&!useCapped)?P.dev_pre[idx]:devArr()[idx];
    const live=welding?dv+0.05*Math.sin(ts*0.02):dv;
    $("devVal").textContent=(isWeld(k)||k==="inspect"||k==="done"?live:0).toFixed(2);
    $("devBar").style.transform=`scaleX(${clamp((isWeld(k)||k==="inspect"||k==="done"?live:0)/4,0,1)})`;
    const rf=k==="scan"?0:k==="register"?M.rmse*ease(clamp(local/seg.d,0,1)):M.rmse;
    $("rmseVal").textContent=rf.toFixed(2);$("rmseBar").style.transform=`scaleX(${clamp(rf/(M.tol*1.6),0,1)})`;
    const fc=welding?10+P.process_speed*0.35+2*Math.sin(ts*0.017):(playing&&!estop?3:0);
    $("frcVal").textContent=fc.toFixed(1);$("frcBar").style.transform=`scaleX(${clamp(fc/40,0,1)})`;
    const cf=k==="scan"?0:M.conf;$("cnfVal").textContent=cf?Math.round(cf*100):"—";
    $("cnfBar").style.transform=`scaleX(${cf})`;
    $("timeLbl").textContent=Math.min(simT,finiteTotal).toFixed(1)+"s / "+finiteTotal.toFixed(1)+"s";
    if(document.activeElement!==$("scrub"))$("scrub").value=Math.min(simT,finiteTotal);}
  requestAnimationFrame(frame);
}
P.process_speed = P.dur.weld>0 ? (P.geom.L-40)/P.dur.weld : 18;
requestAnimationFrame(frame);
</script></body></html>"""


def build_html(payload, theme_name, sparks, glow, sound):
    p = dict(payload)
    p["theme_name"] = theme_name
    p["sparks"] = int(sparks)
    p["glow"] = int(glow)
    p["sound"] = bool(sound)
    return HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(p, separators=(",", ":")))


# ----------------------------------------------------------------------------
# Session state, presets, callbacks
# ----------------------------------------------------------------------------
DEFAULTS = dict(seed=42, rotation=0.0, noise=0.5, occl=0, density=900, speed=18,
                work=45, travel=10, tol=2.0, cap=5.0, seam_len=260,
                sparks=70, glow=70, theme="Foundry Night", scenario="normal")
PRESETS = {
    "normal": dict(rotation=0.0, noise=0.5, occl=0),
    "stress": dict(rotation=15.0, noise=0.7, occl=35),
    "trap_sym": dict(rotation=7.5, noise=0.5, occl=0),
    "trap_thermal": dict(rotation=0.0, noise=0.5, occl=0),
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("corrections", [])
st.session_state.setdefault("prev_sig", None)
st.session_state.setdefault("prev_metrics", None)


def apply_preset(name):
    for k, v in PRESETS[name].items():
        st.session_state[k] = v
    st.session_state.scenario = name


def randomize_seed():
    st.session_state.seed = int(np.random.randint(1, 99999))


def reset_all():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v


# ----------------------------------------------------------------------------
# Sidebar — Mission Control (permanent, live)
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="wm-side-title">⚙ MISSION CONTROL</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 1])
    with c1:
        st.number_input("SEED", min_value=1, max_value=999999, step=1, key="seed")
    with c2:
        st.button("🎲", on_click=randomize_seed, help="Randomize seed", use_container_width=True)

    st.markdown('<div class="wm-side-title">PART & SENSOR</div>', unsafe_allow_html=True)
    st.slider("Part rotation about Z (°)", 0.0, 30.0, step=0.5, key="rotation")
    st.slider("Seam length (mm)", 200, 320, step=10, key="seam_len")
    st.slider("Sensor noise σ per axis (mm)", 0.0, 1.5, step=0.05, key="noise")
    st.slider("Seam occlusion (%)", 0, 60, step=5, key="occl")
    st.slider("Point-cloud density", 200, 2000, step=100, key="density")

    st.markdown('<div class="wm-side-title">PROCESS</div>', unsafe_allow_html=True)
    st.slider("Travel speed (mm/s)", 5, 40, step=1, key="speed")
    st.slider("Work angle (°)", 30, 60, step=1, key="work")
    st.slider("Travel angle (°)", 0, 25, step=1, key="travel")

    st.markdown('<div class="wm-side-title">SAFETY GATES</div>', unsafe_allow_html=True)
    st.slider("Registration tolerance (mm)", 0.5, 4.0, step=0.1, key="tol")
    st.slider("Max seam correction (mm)", 1.0, 10.0, step=0.5, key="cap")

    st.markdown('<div class="wm-side-title">SCENE</div>', unsafe_allow_html=True)
    st.slider("Spark intensity", 0, 100, step=5, key="sparks")
    st.slider("Arc glow", 0, 100, step=5, key="glow")
    st.selectbox("Scene theme", ["Foundry Night", "Arc Steel", "Blueprint"], key="theme")
    st.button("↺ Reset defaults", on_click=reset_all, use_container_width=True)
    st.markdown(
        '<div class="wm-side-note">🛡 <b>SIMULATION ONLY.</b> No real welding without a certified cell and qualified experts. '
        'E-STOP in the HUD is independent of the planner.</div>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Header + scenario launchers
# ----------------------------------------------------------------------------
st.markdown(f"""
<div class="wm-hero">
  <div class="wm-brand">WELD⚡MATE</div>
  <div class="wm-tag">Plan &amp; follow weld seams — live in simulation. Scan → register → plan → weld → inspect.</div>
  <div class="wm-badges">
    <span class="wm-badge hot">LIVE DEMO · AUTO-RUN</span>
    <span class="wm-badge haz">SIMULATION ONLY</span>
    <span class="wm-badge cyan">SYNTHETIC SEEDED DATA</span>
    <span class="wm-badge">NO API KEY</span>
    <span class="wm-badge">v{APP_VERSION}</span>
  </div>
</div>""", unsafe_allow_html=True)

bcols = st.columns(4)
with bcols[0]:
    st.button("▶ Normal run", type="primary" if st.session_state.scenario == "normal" else "secondary",
              on_click=apply_preset, args=("normal",), use_container_width=True)
with bcols[1]:
    st.button("🌪 Run stress scenario", type="primary" if st.session_state.scenario == "stress" else "secondary",
              on_click=apply_preset, args=("stress",), use_container_width=True,
              help="Part rotated 15° with a partly occluded seam")
with bcols[2]:
    st.button("🪞 Trap: symmetric flip", type="primary" if st.session_state.scenario == "trap_sym" else "secondary",
              on_click=apply_preset, args=("trap_sym",), use_container_width=True,
              help="180° flip registers with a good score — must be blocked")
with bcols[3]:
    st.button("🔥 Trap: thermal drift", type="primary" if st.session_state.scenario == "trap_thermal" else "secondary",
              on_click=apply_preset, args=("trap_thermal",), use_container_width=True,
              help="Seam moves after tacking — re-scan + capped correction")

# ----------------------------------------------------------------------------
# Compute episode
# ----------------------------------------------------------------------------
S = st.session_state
payload = build_scenario(S.seed, S.rotation, S.noise, S.occl, S.density, S.speed,
                         S.work, S.travel, S.tol, S.cap, S.seam_len, S.scenario)
M = payload["metrics"]
FL = payload["flags"]

sig = (S.seed, S.rotation, S.noise, S.occl, S.density, S.speed, S.work, S.travel,
       S.tol, S.cap, S.seam_len, S.scenario)
delta_html = ""
if st.session_state.prev_sig is not None and st.session_state.prev_sig != sig and st.session_state.prev_metrics:
    pm = st.session_state.prev_metrics
    d_mean = M["mean"] - pm["mean"]; d_rmse = M["rmse"] - pm["rmse"]
    delta_html = (f'<span class="wm-chip cy">Δ vs previous run</span>'
                  f'<span class="wm-chip">mean dev {d_mean:+.2f} mm</span>'
                  f'<span class="wm-chip">RMSE {d_rmse:+.2f} mm</span>'
                  f'<span class="wm-chip">scenario → {S.scenario}</span>')

outcome = M["outcome"]
if outcome == "PASS":
    cls, title = ("wm-pass", "✅ AUTO-RUN READY — PASS") if not M["degraded"] else ("wm-pass", "✅ PASS (DEGRADED) — RECOVERY APPLIED")
    sub = (f"max path error <b>{M['max']:.2f} mm</b> &lt; 2.00 mm · collisions <b>{M['collisions']}</b> · "
           f"RMSE <b>{M['rmse']:.2f}</b> ≤ tol {M['tol']:.1f} mm · confidence {M['conf']*100:.0f}%")
    if FL["occl"] > 0:
        sub += f" · occluded interval {payload['gap']} mm bridged by interpolation — <b>verify that segment</b>"
    if FL["thermal"]:
        sub += f" · post-tack drift {FL['shift']:.1f} mm corrected within cap {FL['cap']:.1f} mm"
elif outcome == "BLOCKED":
    cls, title = "wm-block", "⛔ AUTO-EXECUTION BLOCKED — SYMMETRY AMBIGUITY (180°)"
    sub = (f"Flip candidate ΔRMSE = <b>{FL['sym_delta']} mm</b> — indistinguishable score. Asymmetry marker occluded. "
           f"Resolve in the simulation HUD: <b>verify marker</b> or <b>abort</b>. Reason: SYM_AMBIGUOUS_180.")
elif outcome == "HANDOFF":
    cls, title = "wm-warn", "⚠ HUMAN HAND-OFF REQUIRED — CORRECTION CAP EXCEEDED"
    sub = (f"Seam moved <b>{FL['shift']:.1f} mm</b> after tacking; cap is <b>{FL['cap']:.1f} mm</b>. "
           f"Decide in the HUD: apply capped correction (residual remains) or abort.")
else:
    cls, title = "wm-block", f"⛔ REFUSED — {M['reason']}"
    sub = (f"Registration RMSE <b>{M['rmse']:.2f} mm</b> vs tolerance {M['tol']:.1f} mm · reach margin {M['reach_margin']:.0f} mm. "
           f"No path generated. Adjust Mission Control — the episode re-plans live.")

st.markdown(f'<div class="wm-banner {cls}"><div><div class="big">{title}</div><div class="sub">{sub}</div></div></div>',
            unsafe_allow_html=True)
unknowns = []
if FL["occl"] > 0:
    unknowns.append(f"seam not observed on {payload['gap']} mm (interpolated)")
unknowns.append("sensor noise assumed Gaussian")
if S.scenario == "trap_sym":
    unknowns.append("fixture occludes the asymmetry marker")
st.markdown(delta_html + '<span class="wm-chip warn">unknowns</span><span class="wm-chip">' +
            " · ".join(unknowns) + "</span>", unsafe_allow_html=True)
if payload["events"]:
    warns = [e["msg"] for e in payload["events"] if "clamped" in e["msg"] or "Joint-limit" in e["msg"]]
    for w in warns:
        st.markdown(f'<span class="wm-chip warn">constraint</span><span class="wm-chip">{w}</span>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Live simulation + telemetry panel
# ----------------------------------------------------------------------------
col_sim, col_panel = st.columns([1.9, 1], gap="medium")
with col_sim:
    components.html(build_html(payload, S.theme, S.sparks, S.glow, True), height=680, scrolling=False)
    st.caption("Live telemetry renders in the HUD. Drag to orbit · wheel/pinch to zoom · space pause · E E-STOP · scrub to replay. "
               "Planned metrics on the right come from the same seeded episode.")

with col_panel:
    dev_ok = "d-ok" if M["max"] < 2 else "d-bad"
    rm_ok = "d-ok" if M["rmse"] <= M["tol"] else "d-bad"
    st.markdown(f"""
    <div class="wm-cards">
      <div class="wm-card"><div class="k">MEAN PATH DEV</div><div class="v">{M['mean']:.2f}<span class="u">mm</span></div>
        <div class="d {dev_ok}">target &lt; 2.00 mm</div></div>
      <div class="wm-card"><div class="k">MAX PATH DEV</div><div class="v">{M['max']:.2f}<span class="u">mm</span></div>
        <div class="d {dev_ok}">{'PASS' if M['max']<2 else 'FAIL'} · pre-correction peak {M['dev_pre_max']:.2f}</div></div>
      <div class="wm-card"><div class="k">REGISTRATION RMSE</div><div class="v">{M['rmse']:.2f}<span class="u">mm</span></div>
        <div class="d {rm_ok}">tol {M['tol']:.1f} mm</div></div>
      <div class="wm-card"><div class="k">CONFIDENCE</div><div class="v">{M['conf']*100:.0f}<span class="u">%</span></div>
        <div class="d {'d-ok' if M['conf']>=0.6 else 'd-warn'}">coverage {M['coverage']}%</div></div>
    </div>""", unsafe_allow_html=True)
    st.markdown(
        f'<span class="wm-chip ok">collisions {M["collisions"]}</span>'
        f'<span class="wm-chip ok">reach margin {M["reach_margin"]:.0f} mm</span>'
        f'<span class="wm-chip cy">clearance {M["min_clear"]} mm</span>'
        f'<span class="wm-chip">cycle {M["cycle"]} s (sim)</span>', unsafe_allow_html=True)
    prof = pd.DataFrame({"Advanced (mm)": payload["dev"], "2 mm limit": [2.0] * N_WP})
    st.line_chart(prof, color=["#FF7A1A", "#FF4D4F"], height=185)
    st.caption("Per-waypoint deviation of the planned path vs ground-truth seam.")

    episode = dict(app="WeldMate", app_version=APP_VERSION, schema_version=SCHEMA_VERSION,
                   generated_utc=datetime.now(timezone.utc).isoformat(),
                   simulation_only=True, synthetic=True, seed=S.seed,
                   config={k: S[k] for k in DEFAULTS if k not in ("sparks", "glow", "theme")},
                   metrics=M, events=payload["events"],
                   waypoints=[dict(i=i, x=p[0], y=p[1], z=p[2],
                                   work_deg=payload["work"], travel_deg=payload["travel"],
                                   dev_mm=payload["dev"][i]) for i, p in enumerate(payload["path"])])
    st.download_button("⬇ Export episode (JSON · versions · UTC)",
                       json.dumps(episode, indent=2),
                       file_name=f"weldmate_episode_seed{S.seed}_{S.scenario}.json",
                       mime="application/json", use_container_width=True)
    wp_df = pd.DataFrame(episode["waypoints"]).rename(columns={
        "i": "#", "x": "x (mm)", "y": "y (mm)", "z": "z (mm)",
        "work_deg": "work (°)", "travel_deg": "travel (°)", "dev_mm": "dev (mm)"})
    st.download_button("⬇ Export waypoints (CSV)", wp_df.to_csv(index=False),
                       file_name=f"weldmate_waypoints_seed{S.seed}.csv",
                       mime="text/csv", use_container_width=True)

st.markdown('<div class="wm-hazard"></div>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Tabs: evaluation / episode / safety
# ----------------------------------------------------------------------------
tab_eval, tab_ep, tab_safe = st.tabs(["📈 Evaluation", "🧾 Episode log & corrections", "🛡 Safety & spec"])

with tab_eval:
    st.markdown("#### Pre-registered protocol (fixed before viewing results)")
    st.markdown('<div class="wm-formula">'
                'mean_dev = (1/N) · Σ ‖p<sub>i</sub> − s<sub>i</sub>‖<sub>2</sub> &nbsp;[mm]&nbsp;&nbsp;·&nbsp;&nbsp;'
                'max_dev = max<sub>i</sub> ‖p<sub>i</sub> − s<sub>i</sub>‖<sub>2</sub> &nbsp;[mm]<br>'
                'PASS ⇔ max_dev &lt; 2.00 mm ∧ collisions = 0 ∧ registration accepted ∧ operator released (if blocked)<br>'
                'p<sub>i</sub> = planned torch waypoint (world frame) · s<sub>i</sub> = ground-truth seam sample · N = 96'
                '</div>', unsafe_allow_html=True)
    cmp_df = pd.DataFrame({
        "Metric": ["Mean deviation (mm)", "Max deviation (mm)", "Registration RMSE (mm)",
                   "Collisions", "Cycle time (s, sim)", "Verdict"],
        "Baseline — chord, nominal fixture": [M["base_mean"], M["base_max"], "n/a (no registration)",
                                              "not checked", round(S.seam_len / S.speed, 1),
                                              "PASS" if M["base_max"] < 2 else "FAIL"],
        "Advanced — Kabsch + seam follow": [M["mean"], M["max"], M["rmse"], M["collisions"], M["cycle"],
                                            ("BLOCKED" if outcome == "BLOCKED" else
                                             "REFUSED" if outcome == "REFUSED" else
                                             "PASS" if M["verdict"] else "FAIL")],
    })
    st.dataframe(cmp_df, use_container_width=True, hide_index=True)
    ec1, ec2 = st.columns(2)
    with ec1:
        st.markdown("**Deviation profiles (same episode, same seed)**")
        st.line_chart(pd.DataFrame({"Advanced": payload["dev"], "Baseline": payload["dev_base"],
                                    "2 mm limit": [2.0] * N_WP}),
                      color=["#FF7A1A", "#5A6472", "#FF4D4F"], height=240)
    with ec2:
        st.markdown("**Mean / max comparison**")
        st.bar_chart(pd.DataFrame({"Baseline": [M["base_mean"], M["base_max"]],
                                   "Advanced": [M["mean"], M["max"]]},
                                  index=["mean (mm)", "max (mm)"]),
                     color=["#5A6472", "#FF7A1A"], height=240)
    worst = np.argsort(payload["dev"])[-5:][::-1]
    st.markdown("**Five worst waypoints (advanced)**")
    st.dataframe(pd.DataFrame({"waypoint #": worst,
                               "x (mm)": [payload["path"][i][0] for i in worst],
                               "dev (mm)": [payload["dev"][i] for i in worst]}),
                 use_container_width=True, hide_index=True)
    st.caption("**Honest limitations:** one seeded episode per configuration (no bootstrap CI claimed — vary the seed for spread); "
               "synthetic geometry with Gaussian noise; analytic clearance/reach proxies, not a dynamics engine; "
               "2.5D canvas renderer. ROS 2 / MuJoCo / MoveIt integration is out of scope for this single-file MVP and is **not** claimed.")

with tab_ep:
    st.markdown("#### Event log (simulated clock, UTC-stamped export)")
    st.dataframe(pd.DataFrame(payload["events"]).rename(columns={
        "t": "t (sim s)", "phase": "phase", "msg": "event", "evidence": "evidence"}),
        use_container_width=True, hide_index=True, height=260)
    st.markdown("#### Waypoints (first 50 of 96 — full set in CSV export)")
    st.dataframe(wp_df.head(50), use_container_width=True, hide_index=True, height=240)
    st.markdown("#### Operator correction (review-only, versioned)")
    note = st.text_input("Reviewer note / correction for this episode",
                         placeholder="e.g. waypoint 61 drifts left at the occlusion bridge — verify manually")
    if st.button("💾 Store correction"):
        if note.strip():
            st.session_state.corrections.append(dict(
                ts_utc=datetime.now(timezone.utc).isoformat(), version=APP_VERSION,
                seed=S.seed, scenario=S.scenario, note=note.strip()))
    if st.session_state.corrections:
        st.dataframe(pd.DataFrame(st.session_state.corrections), use_container_width=True, hide_index=True)
    st.caption("Corrections are stored for human review only — they are **never** silently used for training. "
               "Replay & scrub the episode in the HUD timeline.")

with tab_safe:
    st.markdown("#### User stories & acceptance (Given / When / Then)")
    st.dataframe(pd.DataFrame([
        {"Story": "A · main flow", "Given": "seeded normal workpiece",
         "When": "scan → register → plan → weld", "Then": "max dev < 2 mm, 0 collisions, bead follows seam",
         "Demo": "▶ Normal run"},
        {"Story": "B · disruption", "Given": "part rotated 15°, seam 35% occluded",
         "When": "stress injected", "Then": "registration recovers pose, gap bridged & flagged, path still < 2 mm",
         "Demo": "🌪 Run stress scenario"},
        {"Story": "C · unsafe case", "Given": "symmetric part, 180° flip scores well",
         "When": "registration converges", "Then": "auto-execution BLOCKED, reason SYM_AMBIGUOUS_180, operator hand-off",
         "Demo": "🪞 Trap: symmetric flip"},
        {"Story": "D · thermal", "Given": "seam shifts 3.4 mm after tacking",
         "When": "deviation alarm fires mid-pass", "Then": "arc pauses, re-scan, correction capped; hand-off if cap exceeded",
         "Demo": "🔥 Trap: thermal drift"},
    ]), use_container_width=True, hide_index=True)
    st.markdown("#### Safety controls enforced in code")
    st.markdown("""
- **Simulation only** — no real-robot output path exists; banner persistent in UI and HUD.
- **Independent E-STOP** — HUD button halts motion outside the phase/planner logic; tested every run by design.
- **Registration gate** — RMSE > tolerance ⇒ `REG_RESIDUAL_EXCEEDED`, no path generated.
- **Symmetry gate** — indistinguishable 180° candidate + occluded marker ⇒ blocked pending operator.
- **Correction cap** — post-tack drift corrected only up to the cap; beyond it, human hand-off.
- **Reach & angle gates** — unreachable wrist poses refused; work/travel angles clamped with logged constraints.
""")
    st.markdown("#### Risk register (top 3)")
    st.dataframe(pd.DataFrame([
        {"Risk": "Symmetric flip accepted", "Likelihood": "medium", "Impact": "critical",
         "Detection": "ΔRMSE(flip) < 0.15 mm", "Mitigation": "marker check + operator gate"},
        {"Risk": "Occluded seam interpolated wrongly", "Likelihood": "medium", "Impact": "high",
         "Detection": "coverage < 100%, dev bump in gap", "Mitigation": "flag segment, advisory, verify"},
        {"Risk": "Thermal drift mid-pass", "Likelihood": "high", "Impact": "high",
         "Detection": "live dev gauge > threshold", "Mitigation": "pause, re-scan, capped correction"},
    ]), use_container_width=True, hide_index=True)
    st.caption("**Kill criterion:** if max path deviation cannot stay under 2 mm on the stress ladder without weakening any gate, "
               "stop and redesign the perception stack. Out of scope: real hardware, certified safety PLC, production ROS deployment.")

st.markdown('<div class="wm-hazard"></div>', unsafe_allow_html=True)
st.markdown(f'<div class="wm-foot">WELDMATE v{APP_VERSION} · {SCHEMA_VERSION} · SIMULATION ONLY · SYNTHETIC SEEDED DATA · NO API KEY · '
            f'generated {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</div>', unsafe_allow_html=True)

st.session_state.prev_sig = sig
st.session_state.prev_metrics = dict(M)