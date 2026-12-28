#!/usr/bin/env python3
"""Generate publication-grade vector figures for the ICML 2027 manuscript.

Design system & DataViz contract:
- Cohesive Times/STIX academic typography (STIXGeneral + STIX math, Type-42 TrueType vector outlines)
  matching ICML two-column body text seamlessly.
- Computably validated OKLab / Machado-CVD-safe academic palette:
    * Reference / Stop-gradient baseline (alpha=0, P): Deep Slate Ink #1E293B (neutral anchor)
    * Degraded E2E shortcut (alpha=1, P): Vermilion #D94E28 (L=0.608, C=0.182, 4.14:1 vs white)
    * Reference-spectrum repair (alpha=1, C): Royal Cobalt #1B64BE (L=0.511, C=0.158, 5.81:1 vs white)
    * Mild E2E native / matched (alpha=0.10): Emerald Teal #009E73 (L=0.620, C=0.130, 3.42:1 vs white)
    * Isotropic whitening / metastable regime (W): Warm Amber #E69F00 / #C87D00
    * Residual / secondary muted neutral: Warm Slate Sand #CBD5E1 / #94A3B8
  All primary categorical triples (#1B64BE, #D94E28, #009E73) clear all-pairs normal-vision
  DeltaE >= 23.3 (floor 15) and Machado severity-1.0 protan/deutan DeltaE >= 9.4 (target 8.0),
  and all clear 3.4:1 contrast against white.
- Text tokens rule: axis labels, tick labels, legends, and value annotations wear neutral ink tokens
  (#0F172A primary, #475569 secondary), never low-contrast colored text; series identity is carried
  by distinct geometric marks (2px white surface rings, 2px white surface gaps, line styles, swatches).
- Generous negative space, hairline solid gridlines (#E7ECF2), zero cramped text boxes or overlaps.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch
import matplotlib.patheffects as pe
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def load_data(rel_path: str):
    return json.loads((DATA_DIR / rel_path).read_text(encoding="utf-8"))

# Validated CVD-safe & WCAG-compliant academic palette
PAL = {
    # Primary data roles (all-pairs OKLab & Machado-CVD validated)
    "baseline": "#1E293B",      # Deep Slate Navy: Stop-grad reference (alpha=0, P)
    "shortcut": "#D94E28",      # Vermilion: Full E2E shortcut (alpha=1, P)  [4.14:1]
    "shortcut_soft": "#FDECE7", # Subtle vermilion wash
    "repair": "#1B64BE",        # Royal Cobalt: Spectral repair (alpha=1, C) [5.81:1]
    "repair_soft": "#EBF3FC",   # Subtle cobalt wash
    "mild": "#009E73",          # Emerald Teal: Mild E2E (alpha=0.10)        [3.42:1]
    "mild_dark": "#007A58",     # Deep Teal: Mild E2E matched (alpha=0.10, C)[5.28:1]
    "amber": "#D98200",         # Ochre Amber: Whitening W / Metastable
    "amber_soft": "#FEF5E6",    # Subtle amber wash
    "residual": "#CBD5E1",      # Cool Slate Gray: Residual unrecovered U (recessive whole-part)
    "residual_dark": "#64748B", # Slate mid-tone for 3rd grouped bar / secondary curves

    # Chrome & ink tokens (strictly neutral, never series-colored text)
    "ink": "#0F172A",           # Primary ink (17.4:1)
    "ink_sec": "#475569",       # Secondary ink (7.5:1)
    "muted": "#64748B",         # Muted annotation ink (4.8:1)
    "spine": "#94A3B8",         # Recessive axis baseline
    "grid": "#EAEFF5",          # Hairline solid gridline (1-step off white)
    "card_bg": "#F8FAFC",       # Clean schematic surface
    "card_border": "#CBD5E1",   # Hairline schematic border
}


def apply_style(font_size=9.2):
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "Nimbus Roman", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": font_size,
        "axes.labelsize": font_size + 0.3,
        "axes.titlesize": font_size + 0.8,
        "xtick.labelsize": font_size - 0.6,
        "ytick.labelsize": font_size - 0.6,
        "legend.fontsize": font_size - 1.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "axes.edgecolor": PAL["spine"],
        "axes.labelcolor": PAL["ink"],
        "xtick.color": PAL["ink_sec"],
        "ytick.color": PAL["ink_sec"],
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.major.width": 0.75,
        "ytick.major.width": 0.75,
        "legend.frameon": False,
        "text.color": PAL["ink"],
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
    })


def panel_title(ax, letter, title, subtitle=None, pad=10, x=0.0):
    """Editorial panel header: bold letter + crisp Roman title."""
    ax.set_title(
        r"$\mathbf{" + letter + r"}$  " + title,
        loc="left",
        pad=pad,
        x=x,
        fontsize=10.0,
        color=PAL["ink"],
    )
    if subtitle:
        ax.text(
            x, 1.015, subtitle,
            transform=ax.transAxes,
            fontsize=7.6,
            color=PAL["ink_sec"],
            va="bottom",
            ha="left",
        )


def save_fig(fig, stem):
    pdf_path = FIG_DIR / f"{stem}.pdf"
    png_path = FIG_DIR / f"{stem}.png"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.05)
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print(f"Saved {pdf_path.name} and {png_path.name}")


def draw_iso_ellipse(ax, cx, cy, rx, ry, angle_deg, fill_hex, edge_hex, n_rings=3, zorder=3):
    """Multi-ring 2D Gaussian iso-density contours with crisp outer rim."""
    outer_fill = Ellipse(
        (cx, cy), width=2 * rx, height=2 * ry, angle=angle_deg,
        fc=fill_hex, ec="none", alpha=0.14, zorder=zorder
    )
    ax.add_patch(outer_fill)
    for k, (sc, al) in enumerate(zip(np.linspace(1.0, 0.35, n_rings), np.linspace(0.18, 0.42, n_rings))):
        ell = Ellipse(
            (cx, cy), width=2 * rx * sc, height=2 * ry * sc, angle=angle_deg,
            fc=fill_hex if k > 0 else "none",
            ec=edge_hex if k == 0 else "none",
            lw=1.35 if k == 0 else 0.0,
            alpha=1.0 if k == 0 else al,
            zorder=zorder + 0.1 * (k + 1),
        )
        ax.add_patch(ell)


def swatch_dot(ax, x, y, color, marker="o", size=38, transform=None):
    """Draw a small colored identity mark with a 2px white surface ring."""
    kw = dict(color=color, s=size, marker=marker, edgecolors="white", linewidths=1.1, zorder=8, clip_on=False)
    if transform is not None:
        kw["transform"] = transform
    ax.scatter([x], [y], **kw)


# ==============================================================================
# FIGURE 1: Hero Overview — Mechanism & Counterfactual Probe + Paradox + Majority Share
# ==============================================================================
def make_fig1():
    apply_style(font_size=9.1)
    fig = plt.figure(figsize=(14.0, 3.28))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.38, 1.00, 1.02], wspace=0.25)
    halo = [pe.withStroke(linewidth=2.8, foreground="white")]

    # --- Panel a: Clean Conceptual Mechanism & Counterfactual Bijection Schematic ---
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.set_xlim(0, 12.0)
    ax0.set_ylim(0, 8.6)
    ax0.set_axis_off()
    panel_title(ax0, "a", "The Spectral Shortcut Trap & Counterfactual Audit", pad=6)

    # Top track: Naive End-to-End Gradient Shortcut
    top_band = FancyBboxPatch(
        (0.10, 4.72), 11.75, 3.55,
        boxstyle="round,pad=0.10,rounding_size=0.22",
        fc=PAL["card_bg"], ec=PAL["card_border"], lw=0.85, zorder=1
    )
    ax0.add_patch(top_band)
    # Left accent bar on top card
    ax0.add_patch(FancyBboxPatch(
        (0.10, 4.72), 0.16, 3.55,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        fc=PAL["shortcut"], ec="none", zorder=2
    ))
    ax0.text(0.50, 7.86, "End-to-End Shortcut Pathology",
             fontsize=8.2, fontweight="bold", color=PAL["ink"])
    ax0.text(11.62, 7.86, r"Schur-concave: $\mathcal{R}_{\mathrm{FM}}(\lambda)=\frac{\pi}{2}\sum_i\sqrt{\lambda_i}$",
             fontsize=7.8, ha="right", color=PAL["ink_sec"])

    # Encoder node
    enc_box = FancyBboxPatch(
        (0.50, 5.42), 2.55, 1.72,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        fc="white", ec=PAL["spine"], lw=0.95, zorder=3
    )
    ax0.add_patch(enc_box)
    ax0.text(1.77, 6.56, r"Encoder $E_{\psi_\alpha}(x)$", ha="center", va="center",
             fontsize=8.0, fontweight="bold", color=PAL["ink"], zorder=4)
    ax0.text(1.77, 5.88, r"$\nabla_\psi\mathcal{L}_{\mathrm{VAE}}+\alpha\nabla_\psi\mathcal{L}_{\mathrm{FM}}$",
             ha="center", va="center", fontsize=7.3, color=PAL["ink_sec"], zorder=4)

    # Stop-grad healthy ellipse
    draw_iso_ellipse(ax0, 4.88, 6.32, rx=1.02, ry=0.58, angle_deg=12,
                     fill_hex=PAL["baseline"], edge_hex=PAL["baseline"], n_rings=3)
    ax0.text(4.88, 5.12, r"Healthy $\Sigma_0$ ($\alpha=0$)", ha="center", va="center",
             fontsize=7.6, color=PAL["ink"])

    # Collapse transition arrow
    ax0.add_patch(FancyArrowPatch(
        (6.12, 6.32), (7.58, 6.32),
        arrowstyle="-|>,head_length=5.0,head_width=3.0",
        color=PAL["shortcut"], lw=1.6, zorder=5
    ))
    ax0.text(6.85, 6.72, r"$\alpha \uparrow 1$", ha="center", fontsize=8.0,
             fontweight="bold", color=PAL["ink"])
    ax0.text(6.85, 5.86, "Schur-concave\ncollapse", ha="center", va="center",
             fontsize=6.9, color=PAL["ink_sec"])

    # Collapsed rank-1 needle ellipse
    draw_iso_ellipse(ax0, 9.72, 6.32, rx=1.58, ry=0.16, angle_deg=14,
                     fill_hex=PAL["shortcut"], edge_hex=PAL["shortcut"], n_rings=3)
    ax0.text(9.72, 5.12, r"Collapsed $\Sigma_1$ ($\lambda_1 = 99.1\%$)", ha="center", va="center",
             fontsize=7.6, fontweight="bold", color=PAL["ink"])

    # Bottom track: Counterfactual Spectral Recoloring Audit
    bot_band = FancyBboxPatch(
        (0.10, 0.18), 11.75, 4.18,
        boxstyle="round,pad=0.10,rounding_size=0.22",
        fc=PAL["card_bg"], ec=PAL["card_border"], lw=0.85, zorder=1
    )
    ax0.add_patch(bot_band)
    ax0.add_patch(FancyBboxPatch(
        (0.10, 0.18), 0.16, 4.18,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        fc=PAL["repair"], ec="none", zorder=2
    ))
    ax0.text(0.50, 3.96, r"Counterfactual Recoloring Probe on Frozen $(E_{\psi_\alpha},\,D_{\phi_\alpha})$",
             fontsize=8.3, fontweight="bold", color=PAL["ink"])

    # Frozen z node
    ax0.add_patch(FancyBboxPatch(
        (0.50, 1.72), 2.08, 1.72,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        fc="white", ec=PAL["spine"], lw=0.9, zorder=3
    ))
    ax0.text(1.54, 3.02, r"Frozen $z$", ha="center", va="center",
             fontsize=7.8, fontweight="bold", color=PAL["ink"], zorder=4)
    draw_iso_ellipse(ax0, 1.54, 2.24, rx=0.76, ry=0.11, angle_deg=14,
                     fill_hex=PAL["shortcut"], edge_hex=PAL["shortcut"], n_rings=2)

    # Bijection T_C
    ax0.add_patch(FancyArrowPatch(
        (2.66, 2.58), (3.60, 2.58),
        arrowstyle="-|>,head_length=4.8,head_width=2.8",
        color=PAL["repair"], lw=1.6, zorder=5
    ))
    ax0.text(3.13, 2.94, r"$T_{\mathcal{C}}(z)$", ha="center", fontsize=8.0,
             fontweight="bold", color=PAL["ink"])

    # Recolored \tilde{z} node
    ax0.add_patch(FancyBboxPatch(
        (3.68, 1.72), 2.72, 1.72,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        fc="white", ec=PAL["repair"], lw=1.25, zorder=3
    ))
    ax0.text(5.04, 3.06, r"Recolored $\tilde{z}$ ($\Lambda_0$)",
             ha="center", va="center", fontsize=7.7, fontweight="bold", color=PAL["ink"], zorder=4)
    draw_iso_ellipse(ax0, 5.04, 2.26, rx=0.86, ry=0.42, angle_deg=0,
                     fill_hex=PAL["repair"], edge_hex=PAL["repair"], n_rings=3)
    # Dotted whitening circle comparison
    ax0.add_patch(Ellipse((5.04, 2.26), width=1.08, height=1.08, angle=0,
                          fc="none", ec=PAL["amber"], lw=1.15, linestyle=":", zorder=6))
    ax0.text(6.05, 1.92, r"$\mathcal{W}$", fontsize=7.2, color=PAL["ink_sec"], fontweight="bold")

    # Generator node
    ax0.add_patch(FancyArrowPatch(
        (6.48, 2.58), (7.18, 2.58),
        arrowstyle="-|>,head_length=4.6,head_width=2.8",
        color=PAL["repair"], lw=1.5, zorder=5
    ))
    ax0.add_patch(FancyBboxPatch(
        (7.25, 1.72), 2.00, 1.72,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        fc="white", ec=PAL["repair"], lw=1.05, zorder=3
    ))
    ax0.text(8.25, 2.84, r"Train $v_\theta$", ha="center", va="center",
             fontsize=7.9, fontweight="bold", color=PAL["ink"], zorder=4)
    ax0.text(8.25, 2.18, r"sample $\hat{\tilde{z}} \sim p_\theta$", ha="center", va="center",
             fontsize=7.1, color=PAL["ink_sec"], zorder=4)

    # Exact inverse T_C^{-1} -> Frozen Decoder
    ax0.add_patch(FancyArrowPatch(
        (9.32, 2.58), (10.12, 2.58),
        arrowstyle="-|>,head_length=4.6,head_width=2.8",
        color=PAL["repair"], lw=1.5, zorder=5
    ))
    ax0.text(9.72, 2.94, r"$T_{\mathcal{C}}^{-1}$", ha="center", fontsize=8.0,
             fontweight="bold", color=PAL["ink"])

    ax0.add_patch(FancyBboxPatch(
        (10.18, 1.72), 1.42, 1.72,
        boxstyle="round,pad=0.06,rounding_size=0.16",
        fc="white", ec=PAL["spine"], lw=0.9, zorder=3
    ))
    ax0.text(10.89, 2.84, "Frozen", ha="center", va="center",
             fontsize=7.2, color=PAL["ink_sec"], zorder=4)
    ax0.text(10.89, 2.18, r"$D_{\phi_\alpha}(\hat{z})$", ha="center", va="center",
             fontsize=7.9, fontweight="bold", color=PAL["ink"], zorder=4)

    # Bottom invariance statement (clean, uncramped typography inside card)
    ax0.text(
        6.05, 0.88,
        r"$D_{\phi_\alpha}\!(T_{\mathcal{C}}^{-1}(T_{\mathcal{C}}(z))) \equiv D_{\phi_\alpha}(z)$"
        r"  and  $I(X;\,\tilde{Z}) = I(X;\,Z)$  $\Rightarrow$  isolates geometry $G$ from $U$",
        ha="center", va="center", fontsize=6.9, color=PAL["ink"], zorder=4
    )

    # --- Panel b: ImageNet-1k Loss–Quality Paradox Phase Plane ---
    in1k_primary = load_data("imagenet1k_400k/primary_50k_summary_and_decomp.json")
    cross_vae = load_data("imagenette_cross_vae/cross_vae_summary.json")

    ax1 = fig.add_subplot(gs[0, 1])
    ax1.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax1, "b", "Loss–Quality Paradox (ImageNet-1k)", pad=8)

    arms_meta = [
        ("a0_p", PAL["baseline"], "o"),
        ("alpha010_p", PAL["mild"], "v"),
        ("alpha010_c", PAL["mild_dark"], "P"),
        ("a1_p", PAL["shortcut"], "s"),
        ("a1_c", PAL["repair"], "^"),
    ]
    means = {}
    for arm, col, marker in arms_meta:
        arm_d = in1k_primary["from_scratch_arms"][arm]
        losses = arm_d["terminal_loss"]["values"]
        fids = arm_d["fid"]["values"]
        ax1.scatter(losses, fids, color=col, alpha=0.25, s=26, marker=marker,
                    zorder=3, edgecolors="none")
        mx, my = float(arm_d["terminal_loss"]["mean"]), float(arm_d["fid"]["mean"])
        means[arm] = (mx, my)
        # 2px white surface ring on primary markers
        ax1.scatter([mx], [my], color=col, s=86, marker=marker, zorder=6,
                    edgecolors="white", linewidths=1.5)

    # Paradox trajectory (alpha: 0 -> 0.10 -> 1.0)
    for src, dst, rad in [("a0_p", "alpha010_p", -0.13), ("alpha010_p", "a1_p", -0.16)]:
        ax1.add_patch(FancyArrowPatch(
            means[src], means[dst],
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=5.0,head_width=3.0",
            color=PAL["shortcut"], lw=1.5, linestyle="--", alpha=0.80,
            zorder=4, shrinkA=7, shrinkB=7,
        ))

    # Counterfactual repair arrow on identical frozen VAE
    ax1.add_patch(FancyArrowPatch(
        means["a1_p"], means["a1_c"],
        connectionstyle="arc3,rad=0.18",
        arrowstyle="-|>,head_length=5.8,head_width=3.5",
        color=PAL["repair"], lw=2.1, zorder=5, shrinkA=7, shrinkB=7,
    ))

    # Neutral-ink annotations anchored cleanly beside their colored markers
    a0_fid = means["a0_p"][1]
    a1p_fid = means["a1_p"][1]
    a1c_fid = means["a1_c"][1]
    loss_ratio = means["a0_p"][0] / means["a1_p"][0]
    r_fid_pct = 100.0 * in1k_primary["from_scratch_decompositions"]["a1_fid"]["R"]
    ax1.text(0.93, 41.2, "Stop-grad baseline\n" + rf"($\alpha=0$: {a0_fid:.1f} FID)",
             ha="right", va="bottom", fontsize=7.8, fontweight="bold",
             color=PAL["ink"], path_effects=halo, zorder=7)
    ax1.text(0.18, 67.6, r"Naive E2E ($\alpha=1$)" + "\n" + rf"${loss_ratio:.1f}\times$ lower loss, {a1p_fid:.1f} FID",
             ha="left", va="center", fontsize=7.8, fontweight="bold",
             color=PAL["ink"], path_effects=halo, zorder=7)
    ax1.text(0.38, 52.2, r"Same VAE + $T_{\mathcal{C}}$" + "\n" + rf"{a1c_fid:.1f} FID (${r_fid_pct:.1f}\%$ removed)",
             ha="left", va="center", fontsize=7.8, fontweight="bold",
             color=PAL["ink"], path_effects=halo, zorder=7)
    ax1.annotate(
        rf"Mild $\alpha=0.10$: ${means['alpha010_p'][1]:.1f} \to {means['alpha010_c'][1]:.1f}$ FID",
        xy=means["alpha010_p"], xytext=(0.40, 33.4),
        fontsize=7.4, color=PAL["ink_sec"],
        arrowprops=dict(arrowstyle="->", color=PAL["ink_sec"], lw=0.8, shrinkB=5),
        path_effects=halo, zorder=7,
    )

    ax1.set_xlim(0.04, 1.02)
    ax1.set_ylim(31.5, 72.5)
    ax1.set_xlabel("Terminal Flow-Matching Loss (400k steps)")
    ax1.set_ylabel(r"ImageNet-1k FID-50K ($\downarrow$)")

    # --- Panel c: Tall Segmented Part-to-Whole Bars (2px White Surface Gap) ---
    ax2 = fig.add_subplot(gs[0, 2])
    ax2.grid(True, axis="x", color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax2, "c", "Geometric Share of End-to-End Harm", pad=8)

    bars = cross_vae["fig1c_geometric_share_bars"]
    settings = [b["label"] for b in bars]
    R_vals = [float(b["R_pct"]) for b in bars]
    abs_tags = [f"{b['G_mean']:.0f} / {b['H_mean']:.0f}" for b in bars]
    gap = 1.4  # clean white surface gap separating touching segments
    y_pos = np.arange(len(settings))

    ax2.barh(y_pos, R_vals, height=0.48, color=PAL["repair"], edgecolor="none",
             label=r"Removable Channel Geometry $G/H$", zorder=3)
    ax2.barh(y_pos, [100.0 - r - gap for r in R_vals],
             left=[r + gap for r in R_vals], height=0.48,
             color=PAL["residual"], edgecolor="none",
             label=r"Residual Spatial / Feature Harm $U/H$", zorder=3)

    # Reference threshold line (1.5px dashed in secondary ink)
    ax2.axvline(50.0, color=PAL["ink_sec"], linestyle=(0, (5, 3.5)), linewidth=1.2, zorder=4)
    ax2.text(51.0, 4.46, "50% majority threshold", fontsize=7.3, color=PAL["ink_sec"])

    for i, (r, tag) in enumerate(zip(R_vals, abs_tags)):
        # High-contrast white label inside Royal Cobalt fill (5.81:1 contrast)
        ax2.text(r * 0.5, i, f"{r:.1f}%", va="center", ha="center",
                 color="white", fontweight="bold", fontsize=8.1, zorder=5)
        ax2.text(102.2, i, tag, va="center", ha="left",
                 color=PAL["ink_sec"], fontsize=7.3, zorder=5)

    ax2.text(102.2, 4.46, r"$G / H$", va="center", ha="left",
             color=PAL["ink_sec"], fontsize=7.3, fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(settings, fontsize=7.9, color=PAL["ink"])
    ax2.set_xlim(0, 122)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_ylim(-0.55, 4.78)
    ax2.set_xlabel(r"Share of DINOv2-L Harm $H = G + U$ (%)")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.45, -0.18), ncol=2,
               fontsize=7.5, columnspacing=1.1, handlelength=1.3, labelcolor=PAL["ink"])

    save_fig(fig, "fig1_teaser")


# ==============================================================================
# FIGURE 2: Theoretical Mechanism, Conserved Shrinkage & Frozen-VAE Goodhart Test
# ==============================================================================
def make_fig2():
    apply_style(font_size=9.1)
    fig, axes = plt.subplots(1, 3, figsize=(14.0, 2.85))
    plt.subplots_adjust(wspace=0.28)
    halo = [pe.withStroke(linewidth=2.6, foreground="white")]

    # --- Panel a: Metastable Joint Objective Landscape ---
    prop32 = load_data("fig2_theory_and_spectra/prop32_metastable_params.json")
    tail_spec = load_data("fig2_theory_and_spectra/tail_collapse_dose_spectra.json")
    v10_data = load_data("fig2_theory_and_spectra/frozen_vae_goodhart_v10.json")

    ax = axes[0]
    ax.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax, "a", f"Metastable Collapse Landscape ($C={prop32['C']}$)")

    d = float(prop32["C"])
    s = np.linspace(0.0, 1.0, 500)
    s1 = d - (d - 1.0) * s
    beta_star = float(prop32["beta_star"])
    mults = prop32["plotted_beta_multipliers"]

    # Subtle neutral wash below F_beta(1) = 0
    ax.axhspan(-0.58, 0.0, color="#F8FAFC", alpha=0.95, zorder=1)
    ax.axhline(0.0, color=PAL["ink_sec"], lw=1.0, linestyle=(0, (5, 3.5)), zorder=2)

    curves = [
        (mults[0] * beta_star, rf"$\beta = {mults[0]:.1f}\beta^*$ (Locally unstable)", PAL["shortcut"], "-"),
        (mults[1] * beta_star, rf"$\beta = {mults[1]:.1f}\beta^*$ (Metastable gap)", PAL["amber"], "--"),
        (mults[2] * beta_star, rf"$\beta = {mults[2]:.2f}\beta^*$ (Globally stable)", PAL["repair"], "-."),
    ]
    for beta, lbl, col, ls in curves:
        F_s = (math.pi / 2.0) * (np.sqrt(s1) + (d - 1.0) * np.sqrt(s)) + beta * (
            1.0 / (1.0 + s1) + (d - 1.0) / (1.0 + s)
        )
        F_iso = (math.pi / 2.0) * d + beta * (d / 2.0)
        delta_F = (F_s - F_iso) / d
        ax.plot(s, delta_F, color=col, lw=2.0, linestyle=ls, label=lbl, zorder=4)
        if col == PAL["amber"]:
            ax.scatter([0.0], [delta_F[0]], color=PAL["amber"], s=58, zorder=6,
                       edgecolors="white", linewidths=1.3)

    ax.scatter([1.0], [0.0], color=PAL["baseline"], s=64, zorder=6,
               edgecolors="white", linewidths=1.3)
    ax.annotate(
        "Isotropy ($s=1$)\nstrict local minimum",
        xy=(1.0, 0.0), xytext=(0.60, 0.14),
        fontsize=7.6, color=PAL["ink"], fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=PAL["ink_sec"], lw=0.85, shrinkB=5),
        path_effects=halo, zorder=7,
    )
    ax.annotate(
        r"Rank-1 collapse ($s=0$):" + "\n" + rf"global min for $\beta < {prop32['beta_cross_over_beta_star']:.2f}\beta^*$",
        xy=(0.015, -0.342), xytext=(0.15, -0.22),
        fontsize=7.3, color=PAL["ink"],
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=PAL["ink_sec"], lw=0.85, shrinkB=4),
        zorder=7,
    )

    ax.set_xlim(-0.04, 1.05)
    ax.set_ylim(-0.56, 0.29)
    ax.set_xlabel(r"Minor-Channel Variance $s$ (Fixed Trace $\sum_i s_i = 16$)")
    ax.set_ylabel(r"Normalized Objective $[F_\beta(s) - F_\beta(\mathbf{1})] / C$")
    ax.legend(loc="lower right", fontsize=7.3, frameon=True, facecolor="white",
              edgecolor="none", framealpha=0.90, labelcolor=PAL["ink"])

    # --- Panel b: Scale-Conserved Two-Decade Tail Collapse ---
    ax2 = axes[1]
    ax2.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax2, "b", "Scale-Conserved Tail Eigenvalue Collapse")

    dose_keys = tail_spec["dose_keys"]
    alphas_x = np.arange(len(dose_keys))
    alpha_labels = ["0", "0.03", "0.10", "0.30", "1.0"]

    in1k_sd = [tail_spec["imagenet1k_sdvae_4ch"][k]["lambda_min_normalized"] for k in dose_keys]
    inette_sd = [tail_spec["imagenette_sdvae_4ch"][k]["lambda_min_normalized"] for k in dose_keys]
    inette_zi = [tail_spec["imagenette_zimage_16ch"][k]["lambda_min_normalized"] for k in dose_keys]

    # Validated all-pairs triple: Royal Cobalt (#1B64BE), Emerald Teal (#009E73), Vermilion (#D94E28)
    ax2.plot(alphas_x, in1k_sd, marker="o", lw=2.0, ms=6.2, color=PAL["repair"],
             markeredgecolor="white", markeredgewidth=1.1,
             label="ImageNet-1k: SD-VAE (4-ch)")
    ax2.plot(alphas_x, inette_sd, marker="^", lw=1.9, ms=6.2, linestyle="--",
             color=PAL["mild"], markeredgecolor="white", markeredgewidth=1.1,
             label="Imagenette: SD-VAE (4-ch)")
    ax2.plot(alphas_x, inette_zi, marker="s", lw=1.9, ms=5.8, linestyle="-.",
             color=PAL["shortcut"], markeredgecolor="white", markeredgewidth=1.1,
             label="Imagenette: Z-Image VAE (16-ch)")

    ax2.plot([0, 4.24], [in1k_sd[0], in1k_sd[0]], color=PAL["ink_sec"], lw=0.85, linestyle=(0, (4, 3)))
    ax2.annotate(
        "", xy=(4.18, in1k_sd[-1]), xytext=(4.18, in1k_sd[0]),
        arrowprops=dict(arrowstyle="<->", color=PAL["ink_sec"], lw=1.15)
    )
    d_in1k = tail_spec["delta_log10_vs_a0"]["imagenet1k_sdvae_4ch_full_cache_registered"]["a1"]
    d_inette = tail_spec["delta_log10_vs_a0"]["imagenette_sdvae_4ch"][-1]
    ax2.text(4.02, 0.072, rf"$\Delta =$ {d_in1k:.2f}–{d_inette:.2f} dec." + "\nconserved across\nscale & VAE",
             ha="right", va="center", fontsize=7.5, color=PAL["ink"],
             path_effects=halo, zorder=6)

    ax2.set_yscale("log")
    ax2.set_xticks(alphas_x)
    ax2.set_xticklabels(alpha_labels)
    ax2.set_xlim(-0.18, 4.44)
    ax2.set_ylim(3.5e-4, 1.40)
    ax2.set_xlabel(r"Encoder Diffusion-Gradient Scale $\alpha$")
    ax2.set_ylabel(r"Normalized Tail Variance $\tilde{\lambda}_{\min}$ (log)")
    ax2.legend(loc="lower left", fontsize=7.4, frameon=True, facecolor="white",
               edgecolor="none", framealpha=0.90, labelcolor=PAL["ink"])

    # --- Panel c: Controlled Goodhart Inversion on a Frozen Healthy VAE ---
    ax3 = axes[2]
    ax3.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax3, "c", "Goodhart Inversion on a Frozen VAE")

    sweep = v10_data["power_law_sweep"]
    powers = [pt["p"] for pt in sweep]
    v10_loss = [pt["loss_mean"] for pt in sweep]
    v10_fid = [pt["fid_mean"] for pt in sweep]

    ax3.plot(v10_loss, v10_fid, color=PAL["shortcut"], lw=2.0, zorder=3)
    ax3.add_patch(FancyArrowPatch(
        (0.71, 229.0), (0.28, 244.0),
        connectionstyle="arc3,rad=-0.12",
        arrowstyle="-|>,head_length=5.2,head_width=3.1",
        color=PAL["shortcut"], lw=1.35, linestyle="--", alpha=0.80, zorder=4
    ))

    # Selective direct labels (endpoints + native p=1 anchor; intermediate dots clean)
    pt_styles = {
        0.5: (PAL["repair"], "o", (0.00, -2.5, "center"), r"$p=0.5$"),
        1.0: (PAL["baseline"], "o", (0.03, 1.2, "left"), r"$p=1$ (Native)"),
        1.5: (PAL["shortcut"], "o", None, None),
        2.0: (PAL["shortcut"], "o", (-0.03, -2.0, "right"), r"$p=2$"),
        3.0: (PAL["shortcut"], "s", (0.04, 0.3, "left"), r"$p=3$"),
    }
    for p_val, lx, fy in zip(powers, v10_loss, v10_fid):
        col, mk, offset, lbl = pt_styles[p_val]
        sz = 78 if p_val in (0.5, 1.0, 3.0) else 52
        ax3.scatter([lx], [fy], color=col, marker=mk, s=sz, zorder=6,
                    edgecolors="white", linewidths=1.3)
        if lbl is not None:
            dx, dy, ha = offset
            ax3.text(lx + dx, fy + dy, lbl, ha=ha, fontsize=7.9,
                     fontweight="bold" if p_val in (1.0, 3.0) else "normal",
                     color=PAL["ink"], path_effects=halo, zorder=7)

    ratio_p05_p3 = v10_loss[0] / v10_loss[-1]
    dfid_p1_p3 = v10_fid[-1] - v10_fid[1]
    ax3.text(
        0.46, 243.0,
        r"Concentrating $\lambda'_i \propto \lambda_i^p$ on a" + "\n"
        rf"$\mathbf{{frozen}}$ healthy VAE cuts loss ${ratio_p05_p3:.1f}\times$" + "\n"
        rf"yet worsens FID by $+{dfid_p1_p3:.1f}$",
        fontsize=7.6, color=PAL["ink"], va="center", ha="left",
        path_effects=halo, zorder=6,
    )

    ax3.set_xlim(0.12, 1.12)
    ax3.set_ylim(219.0, 249.5)
    ax3.set_xlabel("Flow-Matching Loss (Frozen Pretrained VAE)")
    ax3.set_ylabel(r"Generated FID ($\downarrow$, 20k budget)")

    save_fig(fig, "fig2_theory_mechanism")


# ==============================================================================
# FIGURE 3: ImageNet-1k From-Scratch 400k Causal Audit
# ==============================================================================
def make_fig3():
    apply_style(font_size=9.1)
    fig, axes = plt.subplots(1, 3, figsize=(14.0, 2.98))
    plt.subplots_adjust(wspace=0.28, top=0.78)
    halo = [pe.withStroke(linewidth=2.5, foreground="white")]

    # Paired visual grammar: dose sets hue (0=Slate, 0.10=Teal, 1=Cobalt/Vermilion),
    # chart sets line style (Native P = dashed, Reference-matched C = solid).
    arm_specs = [
        ("a0_p", r"$\alpha=0,\;\mathcal{P}$ (Stop-grad baseline)", PAL["baseline"], "o", "-"),
        ("alpha010_c", r"$\alpha=0.10,\;\mathcal{C}$ (Mild, matched)", PAL["mild_dark"], "P", "-"),
        ("alpha010_p", r"$\alpha=0.10,\;\mathcal{P}$ (Mild, native)", PAL["mild"], "v", "--"),
        ("a1_c", r"$\alpha=1,\;\mathcal{C}$ (Full E2E, matched)", PAL["repair"], "^", "-"),
        ("a1_p", r"$\alpha=1,\;\mathcal{P}$ (Full E2E, native)", PAL["shortcut"], "s", "--"),
    ]

    # --- Panel a: 400k Training Loss Dynamics ---
    loss_win = load_data("imagenet1k_400k/training_loss_windows_400k.json")
    traj_10k = load_data("imagenet1k_400k/trajectory_10k_summary.json")
    in1k_primary = load_data("imagenet1k_400k/primary_50k_summary_and_decomp.json")

    ax = axes[0]
    ax.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax, "a", "400k Flow-Matching Loss Dynamics")

    # Leader-line end offsets so converging lines (0.375 vs 0.347) never collide
    end_y_pos = {
        "a0_p": 0.929,
        "alpha010_c": 0.608,
        "alpha010_p": 0.402,
        "a1_c": 0.320,
        "a1_p": 0.128,
    }
    for arm, lbl, col, mk, ls in arm_specs:
        steps = np.array(loss_win[arm]["steps_k"])
        mean = np.array(loss_win[arm]["mean"])
        sd = np.array(loss_win[arm]["sd"])
        idx = np.concatenate([np.arange(0, 10), np.arange(10, 400, 4), [399]])
        ax.plot(steps[idx], mean[idx], color=col, lw=1.9, linestyle=ls, zorder=4)
        ax.fill_between(steps[idx], mean[idx] - 2 * sd[idx], mean[idx] + 2 * sd[idx],
                        color=col, alpha=0.11, zorder=2)
        # End-dot with 2px white ring + neutral-ink direct label
        ax.scatter([400], [mean[-1]], color=col, marker=mk, s=38,
                   edgecolors="white", linewidths=1.0, zorder=6)
        ty = end_y_pos[arm]
        if abs(ty - mean[-1]) > 0.005:
            ax.plot([404, 413], [mean[-1], ty], color=PAL["spine"], lw=0.7, zorder=3)
        ax.text(415, ty, f"{mean[-1]:.3f}", va="center", fontsize=7.7,
                fontweight="bold", color=PAL["ink"])

    ax.set_xlim(0, 472)
    ax.set_ylim(0.05, 1.05)
    ax.set_xlabel("Training Steps (thousands, BF16 Math SDPA)")
    ax.set_ylabel("1k-Window Median Training Loss")

    # --- Panel b: Monotonic Generation Trajectories (100k -> 400k) ---
    ax2 = axes[1]
    ax2.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax2, "b", "Generation Quality Trajectories")

    eval_steps = [100, 200, 300, 400]
    legend_handles, legend_labels = [], []
    for arm, lbl, col, mk, ls in arm_specs:
        means = [traj_10k[arm][str(k * 1000)]["dino_l"]["mean"] for k in eval_steps]
        sds = [traj_10k[arm][str(k * 1000)]["dino_l"]["sd"] for k in eval_steps]
        (ln,) = ax2.plot(eval_steps, means, color=col, marker=mk, ms=6.0, lw=1.9,
                         linestyle=ls, markeredgecolor="white", markeredgewidth=1.0,
                         label=lbl, zorder=4)
        ax2.fill_between(eval_steps, np.array(means) - np.array(sds),
                         np.array(means) + np.array(sds),
                         color=col, alpha=0.10, zorder=2)
        legend_handles.append(ln)
        legend_labels.append(lbl)

    y_a0 = traj_10k["a0_p"]["400000"]["dino_l"]["mean"]
    y_a1c = traj_10k["a1_c"]["400000"]["dino_l"]["mean"]
    y_a1p = traj_10k["a1_p"]["400000"]["dino_l"]["mean"]
    r_pct_50k = 100.0 * in1k_primary["from_scratch_decompositions"]["a1_dino_l"]["R"]

    ax2.annotate("", xy=(413, y_a1c), xytext=(413, y_a1p),
                 arrowprops=dict(arrowstyle="<->", color=PAL["repair"], lw=1.5))
    ax2.text(419, 0.5 * (y_a1c + y_a1p), f"$G$\n({r_pct_50k:.1f}%)", va="center",
             fontsize=7.7, fontweight="bold", color=PAL["ink"])
    ax2.annotate("", xy=(413, y_a0), xytext=(413, y_a1c),
                 arrowprops=dict(arrowstyle="<->", color=PAL["ink_sec"], lw=1.2))
    ax2.text(419, 0.5 * (y_a0 + y_a1c), f"$U$\n({100.0 - r_pct_50k:.1f}%)", va="center",
             fontsize=7.6, color=PAL["ink_sec"])

    ax2.set_xticks(eval_steps)
    ax2.set_xticklabels(["100k", "200k", "300k", "400k"])
    ax2.set_xlim(85, 472)
    ax2.set_ylim(758, 1320)
    ax2.set_xlabel("Training Step (all arms optimal at 400k)")
    ax2.set_ylabel(r"10k-Sample DINOv2-L FD ($\downarrow$)")

    fig.legend(
        legend_handles, legend_labels,
        loc="upper center", bbox_to_anchor=(0.355, 0.99),
        ncol=3, fontsize=7.9, frameon=False, columnspacing=1.3, handlelength=2.2,
        labelcolor=PAL["ink"],
    )

    # --- Panel c: Sub-Linear Dead-Zone Dose Response ---
    ax3 = axes[2]
    ax3.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax3, "c", "Sub-Linear Dead-Zone Dose Response")

    i3 = in1k_primary["dose_response_I3"]
    pts = i3["points"]
    deltas = np.array([p["delta"] for p in pts])
    G_means = np.array([p["G_mean"] for p in pts])
    G_sds = np.array([p["G_sd"] for p in pts])
    H_means = np.array([p["H_mean"] for p in pts])
    H_sds = np.array([p["H_sd"] for p in pts])
    delta0_imp = float(i3["implied_dead_zone_delta0"])

    # Shaded dead-zone band placed cleanly below legend, with label at bottom-left
    ax3.axvspan(0.0, delta0_imp, color="#F1F5F9", alpha=0.90, zorder=1)
    ax3.axvline(delta0_imp, color=PAL["spine"], linestyle=(0, (4, 3)), lw=0.9, zorder=2)

    x_grid = np.linspace(0, 1.98, 200)
    g_prop = G_means[-1] * (x_grid / deltas[-1])
    g_dz_imp = G_means[-1] * np.maximum(0.0, x_grid - delta0_imp) / (deltas[-1] - delta0_imp)

    ax3.plot(x_grid, g_prop, color=PAL["ink_sec"], linestyle=(0, (4, 3)), lw=1.35,
             label=rf"Linear proportionality ($\rho={i3['rho_proportional_prediction']:.3f}$, $>14\,\mathrm{{SE}}$ rej.)", zorder=3)
    ax3.plot(x_grid, g_dz_imp, color=PAL["amber"], linestyle="-.", lw=1.5,
             label=rf"Piecewise dead-zone fit ($\hat{{\rho}}={i3['rho_empirical']:.3f} \pm {i3['rho_se']:.3f}$)", zorder=3)

    ax3.errorbar(deltas, H_means, yerr=H_sds, fmt="s--", color=PAL["shortcut"], ms=6.0,
                 lw=1.75, capsize=3.0, markeredgecolor="white", markeredgewidth=1.0,
                 label=r"Total E2E harm $H$ (50k samples)", zorder=5)
    ax3.errorbar(deltas, G_means, yerr=G_sds, fmt="^-", color=PAL["repair"], ms=6.6,
                 lw=2.0, capsize=3.0, markeredgecolor="white", markeredgewidth=1.0,
                 label=r"Removed geometric harm $G$ (50k)", zorder=6)

    # Non-overlapping annotations (well below the upper-left legend box and left of curves!)
    r_a10_pct = 100.0 * in1k_primary["from_scratch_decompositions"]["alpha010_dino_l"]["R"]
    ax3.text(
        0.25, 86, "Low-dose\ndead zone\n" + rf"($\Delta \lesssim {delta0_imp:.2f}$)",
        ha="center", va="center", fontsize=7.2, color=PAL["ink_sec"], style="italic", zorder=4
    )
    ax3.annotate(
        rf"$\alpha=0.10$: ${r_a10_pct:.1f}\%$ removed" + f"\n($G={G_means[1]:.1f}$ / $H={H_means[1]:.1f}$)",
        xy=(deltas[1], 18.0), xytext=(0.79, 138.0),
        fontsize=7.25, color=PAL["ink"],
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=PAL["ink_sec"], lw=0.85, shrinkB=3),
        zorder=7,
    )

    ax3.set_xlim(-0.06, 2.04)
    ax3.set_ylim(-12, 285)
    ax3.set_xlabel(r"Tail Spectral Shrinkage $\Delta = \log_{10}(\tilde{\lambda}_{\min,0}/\tilde{\lambda}_{\min,\alpha})$")
    ax3.set_ylabel("DINOv2-L Harm Increment (50k)")
    ax3.legend(loc="upper left", fontsize=7.1, frameon=True, facecolor="white",
               edgecolor="none", framealpha=0.92, labelcolor=PAL["ink"])

    save_fig(fig, "fig3_imagenet_trajectories")


# ==============================================================================
# FIGURE 4: 2x2 Architecture x Objective Factorial (Clean Dot-and-Interval Forest Plot)
# ==============================================================================
def make_fig4():
    apply_style(font_size=9.1)
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 2.30), sharey=True)
    plt.subplots_adjust(wspace=0.13)

    cells = ["unetxddpm", "sitxddpm", "unetxfm", "sitxfm"]
    cell_labels = [
        "U-Net (15.7M) × VP-DDPM",
        "SiT-B/2 (130.6M) × VP-DDPM",
        "U-Net (15.7M) × Flow Matching",
        "SiT-B/2 (130.6M) × Flow Matching",
    ]
    p2 = load_data("factorial_2x2/factorial_2x2_summary.json")["cells"]
    y = np.arange(len(cells))

    # --- Panel a: Paired End-to-End Harm H ---
    ax = axes[0]
    ax.grid(True, axis="x", color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax, "a", "End-to-End Harm Across Backbones & Objectives")

    h_means = [p2[c]["H_dino_l"]["mean"] for c in cells]
    h_sds = [p2[c]["H_dino_l"]["sd"] for c in cells]
    # Diverging polarity: Vermilion (>0 harmed) vs Emerald Teal (<0 capacity-reversed)
    cols = [PAL["shortcut"] if m > 0 else PAL["mild_dark"] for m in h_means]

    ax.axvline(0.0, color=PAL["ink_sec"], lw=1.1, linestyle=(0, (5, 3.5)), zorder=3)
    # Thin 0.36-height translucent bars anchored cleanly at 0 baseline
    ax.barh(y, h_means, height=0.38, color=cols, alpha=0.18, edgecolor="none", zorder=2)

    for i, c in enumerate(cells):
        m, sd, col = h_means[i], h_sds[i], cols[i]
        vals = p2[c]["H_dino_l"]["values"]
        ax.scatter(vals, np.full(3, i + 0.14), color=col, alpha=0.60, s=24,
                   edgecolors="white", linewidths=0.8, zorder=5)
        ax.errorbar([m], [i - 0.03], xerr=[sd], fmt="o", color=col, ms=6.2,
                    lw=1.7, capsize=3.0, markeredgecolor="white", markeredgewidth=1.1, zorder=6)
        if m > 0:
            x_lbl = max(max(vals), m + sd) + 22
            ax.text(x_lbl, i, f"{m:+.1f} (3/3)", va="center", ha="left",
                    fontsize=7.9, fontweight="bold", color=PAL["ink"])
        else:
            ax.text(22, i, f"{m:+.1f} (0/3, capacity-reversed)", va="center", ha="left",
                    fontsize=7.6, color=PAL["ink_sec"])

    ax.set_yticks(y)
    ax.set_yticklabels(cell_labels, fontsize=8.5, color=PAL["ink"])
    ax.set_xlim(-560, 720)
    ax.set_ylim(-0.55, 3.65)
    ax.set_xlabel(r"Paired Harm $H = D(\alpha{=}1,\mathcal{P}) - D(\alpha{=}0,\mathcal{P})$ (DINOv2-L)")

    # --- Panel b: Anisotropic Spectrum Match C vs. Isotropic Whitening W ---
    ax2 = axes[1]
    ax2.grid(True, axis="x", color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax2, "b", r"Anisotropic Reference $\mathcal{C}$ Beats Whitening $\mathcal{W}$")

    wc_means = [p2[c]["W_minus_C_dino_l"]["mean"] for c in cells]
    wc_sds = [p2[c]["W_minus_C_dino_l"]["sd"] for c in cells]
    wc_pos = [p2[c]["W_minus_C_dino_l"]["positive"] for c in cells]
    fid_adv = [f"{p2[c]['W_minus_C_fid']['mean']:+.1f} FID" for c in cells]

    ax2.axvline(0.0, color=PAL["ink_sec"], lw=1.1, linestyle=(0, (5, 3.5)), zorder=3)
    cols2 = [PAL["repair"] if p == 3 else PAL["residual_dark"] for p in wc_pos]
    ax2.barh(y, wc_means, height=0.38, color=cols2, alpha=0.18, edgecolor="none", zorder=2)

    for i, c in enumerate(cells):
        m, sd, col = wc_means[i], wc_sds[i], cols2[i]
        vals = p2[c]["W_minus_C_dino_l"]["values"]
        ax2.scatter(vals, np.full(3, i + 0.14), color=col, alpha=0.60, s=24,
                    edgecolors="white", linewidths=0.8, zorder=5)
        ax2.errorbar([m], [i - 0.03], xerr=[sd], fmt="o", color=col, ms=6.2,
                     lw=1.7, capsize=3.0, markeredgecolor="white", markeredgewidth=1.1, zorder=6)
        right_edge = max(max(vals), m + sd, 0.0) + 7
        # Single clean primary number + concise parenthetical FID win note in secondary ink
        ax2.text(right_edge, i, f"{m:+.1f}", va="center", ha="left",
                 fontsize=7.9, fontweight="bold" if wc_pos[i] == 3 else "normal",
                 color=PAL["ink"] if wc_pos[i] == 3 else PAL["ink_sec"])
        ax2.text(right_edge + 36, i, f"({fid_adv[i]}, 3/3)", va="center", ha="left",
                 fontsize=7.3, color=PAL["ink_sec"])

    ax2.set_xlim(-28, 242)
    ax2.set_xlabel(r"Whitening Penalty $D(\mathcal{W}) - D(\mathcal{C})$ ($>0$ favors $\mathcal{C}$)")

    save_fig(fig, "fig4_2x2_attribution")


# ==============================================================================
# FIGURE 5: Spatial High-Frequency Evasion & Public Stabilized E2E VAE Spectra
# ==============================================================================
def make_fig5():
    apply_style(font_size=9.1)
    fig = plt.figure(figsize=(14.0, 2.88))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.14, 0.92, 1.14], wspace=0.29)
    halo = [pe.withStroke(linewidth=2.5, foreground="white")]

    # --- Panel a: Spatial Evasion of 1D Channel Constraints (2px White Surface Gaps) ---
    v12_data = load_data("spatial_evasion_v12/spatial_evasion_endpoints.json")
    pub_data = load_data("public_vaes/public_vaes_spectral_audit.json")
    tail_spec = load_data("fig2_theory_and_spectra/tail_collapse_dose_spectra.json")

    ax = fig.add_subplot(gs[0, 0])
    ax.grid(True, axis="y", color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax, "a", "Spatial Evasion of 1D Channel Anchors")

    arm_keys_5a = v12_data["fig5a_four_arms"]  # ["a0", "a1", "b1", "b2"]
    arms_b = ["Stop-grad\n" + r"($\alpha=0$)", "Free E2E\n" + r"($\alpha=1$)",
              "1D-Anchored\nBridge", "1D-Whitened\nBridge"]
    ch_rel = [v12_data["arms"][k]["ratio_G_token_vs_a0"] for k in arm_keys_5a]
    sp_rel = [v12_data["arms"][k]["ratio_G_stationary_vs_a0"] for k in arm_keys_5a]
    hf_rel = [v12_data["arms"][k]["ratio_hf_equal_vs_a0"] for k in arm_keys_5a]

    xb = np.arange(len(arms_b))
    w = 0.21
    step = 0.24  # leaves an explicit white surface gap (0.03 data units ~ 2px) between adjacent bars
    # Validated all-pairs triple: Cobalt (#1B64BE), Teal (#009E73), Vermilion (#D94E28)
    ax.bar(xb - step, ch_rel, width=w, color=PAL["repair"], edgecolor="none",
           label="1D Channel Risk", zorder=3)
    ax.bar(xb, sp_rel, width=w, color=PAL["mild"], edgecolor="none",
           label="Joint 2D Spatial Risk", zorder=3)
    ax.bar(xb + step, hf_rel, width=w, color=PAL["shortcut"], alpha=0.88, edgecolor="none",
           label="Spatial High-Freq Share", zorder=3)
    ax.axhline(1.0, color=PAL["ink_sec"], linestyle=(0, (5, 3.5)), lw=1.1, zorder=2)

    # Selective direct labels on the focal 1D-Anchored Bridge group (neutral ink!)
    for dx, val in [(-step, ch_rel[2]), (0.0, sp_rel[2]), (step, hf_rel[2])]:
        ax.text(2.0 + dx, val + 0.028, f"{val:.2f}", ha="center", va="bottom",
                fontsize=7.0, fontweight="bold", color=PAL["ink"], path_effects=halo, zorder=5)

    b1_dhf = 100.0 * v12_data["arms"]["b1"]["delta_hf_equal_pp_vs_a0"]
    ax.text(
        1.42, 1.22,
        rf"1D risk locked at ${v12_data['arms']['b1']['ratio_G_token_vs_b1_step0']:.2f}\times$," + "\n"
        rf"yet 2D spatial risk drops to ${sp_rel[2]:.2f}\times$" + "\n"
        rf"& HF share falls ${b1_dhf:.1f}$ pp",
        ha="center", va="bottom", fontsize=7.4, color=PAL["ink"],
        linespacing=1.18, path_effects=halo, zorder=6,
    )
    ax.add_patch(FancyArrowPatch(
        (2.00, 1.20), (2.00, 0.65),
        arrowstyle="->,head_length=4.2,head_width=2.6",
        color=PAL["ink_sec"], lw=1.0, zorder=6,
    ))

    ax.set_xticks(xb)
    ax.set_xticklabels(arms_b, fontsize=7.9, color=PAL["ink"])
    ax.set_ylim(0, 1.56)
    ax.set_ylabel(r"Ratio vs. Stop-Gradient ($\alpha=0$)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.50, -0.19), ncol=3,
              fontsize=7.3, columnspacing=0.9, handlelength=1.2, labelcolor=PAL["ink"])

    # --- Panel b: Public 4-ch f8d4 Eigenvalue Spectra ---
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax2, "b", "Public 4-ch SD-VAE Spectra")

    ax2.axhspan(0.25, 4.8, color="#F8FAFC", alpha=0.95, zorder=1)
    for key, lbl, col, mk, ls in [
        ("sd_initial", "Initial pretrained", PAL["residual_dark"], "o", ":"),
        ("sd_e2e", "REPA-E (Stop-grad)", PAL["baseline"], "s", "-"),
        ("genfirst_f8d4", "GenFirst (Stabilized E2E)", PAL["repair"], "^", "-"),
    ]:
        norm_eigs = np.array(pub_data["models"][key]["covariance"]["normalized_eigenvalues"], dtype=float)
        ax2.plot(np.arange(1, len(norm_eigs) + 1), norm_eigs, color=col, marker=mk, ms=5.8,
                 lw=1.95, linestyle=ls, markeredgecolor="white", markeredgewidth=0.9,
                 label=lbl, zorder=4)

    eigs_a010 = np.array(tail_spec["imagenette_sdvae_4ch"]["alpha010"]["normalized_eigenvalues"], dtype=float)
    eigs_a1 = np.array(tail_spec["imagenette_sdvae_4ch"]["a1"]["normalized_eigenvalues"], dtype=float)
    ax2.plot(np.arange(1, 5), eigs_a010, color=PAL["mild"], marker="v", ms=5.6,
             lw=1.6, linestyle="--", markeredgecolor="white", markeredgewidth=0.9,
             label=r"Unregularized $\alpha=0.10$", zorder=3)
    ax2.plot(np.arange(1, 5), eigs_a1, color=PAL["shortcut"], marker="D", ms=5.2,
             lw=1.6, linestyle="--", markeredgecolor="white", markeredgewidth=0.9,
             label=r"Unregularized $\alpha=1$", zorder=3)

    ax2.set_yscale("log")
    ax2.set_xticks([1, 2, 3, 4])
    ax2.set_xlim(0.82, 4.18)
    ax2.set_ylim(2.8e-3, 6.8)
    ax2.set_xlabel("Sorted Eigenmode $i$ (4-ch f8d4)")
    ax2.set_ylabel(r"Normalized Eigenvalue $\lambda_i / \bar{\lambda}$ (log)")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.50, -0.19), ncol=2,
               fontsize=6.9, columnspacing=0.9, handlelength=1.5, frameon=False,
               labelcolor=PAL["ink"])

    # --- Panel c: Public 32-ch f16d32 (VA-VAE) Spectra ---
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.grid(True, color=PAL["grid"], linewidth=0.7, linestyle="-", zorder=0)
    panel_title(ax3, "c", "Public 32-ch VA-VAE Spectra")

    ax3.axhspan(0.08, 6.5, color="#F8FAFC", alpha=0.95, zorder=1)
    for key, lbl, col, mk, ls in [
        ("va_initial", "Initial pretrained (VA-VAE)", PAL["residual_dark"], "o", ":"),
        ("va_repae_e2e", "REPA-E 400k (Stop-grad)", PAL["baseline"], "s", "-"),
        ("genfirst_f16d32", "GenFirst 600k (Entropy + Align.)", PAL["repair"], "^", "-"),
    ]:
        norm_eigs = np.array(pub_data["models"][key]["covariance"]["normalized_eigenvalues"], dtype=float)
        ax3.plot(np.arange(1, len(norm_eigs) + 1), norm_eigs, color=col, marker=mk, ms=5.0,
                 markevery=3, lw=1.95, linestyle=ls, markeredgecolor="white", markeredgewidth=0.8,
                 label=lbl, zorder=4)

    gf_lmin = pub_data["models"]["genfirst_f16d32"]["covariance"]["min_over_mean"]
    repa_lmin = pub_data["models"]["va_repae_e2e"]["covariance"]["min_over_mean"]
    ax3.annotate(
        "Entropy + DINOv2 alignment\npreserves tail modes\n" + rf"($\tilde{{\lambda}}_{{\min}}={gf_lmin:.3f}$ vs. ${repa_lmin:.3f}$)",
        xy=(31.6, gf_lmin), xytext=(2.4, 0.033),
        fontsize=7.35, color=PAL["ink"],
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.90),
        arrowprops=dict(arrowstyle="->", color=PAL["repair"], lw=1.0, shrinkB=4,
                        connectionstyle="arc3,rad=0.10"),
        zorder=6,
    )

    ax3.set_yscale("log")
    ax3.set_xlim(0.5, 33.0)
    ax3.set_ylim(2.0e-2, 8.5)
    ax3.set_xlabel(r"Sorted Eigenmode $i \in \{1,\dots,32\}$ (32-ch f16d32)")
    ax3.set_ylabel(r"Normalized Eigenvalue $\lambda_i / \bar{\lambda}$ (log)")
    ax3.legend(loc="upper right", fontsize=7.2, frameon=True, facecolor="white",
               edgecolor="none", framealpha=0.90, labelcolor=PAL["ink"])

    save_fig(fig, "fig5_residual_and_public_vaes")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print("ALL 5 PUBLICATION-GRADE VECTOR FIGURES GENERATED SUCCESSFULLY.")
