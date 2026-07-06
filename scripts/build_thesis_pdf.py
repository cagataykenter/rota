#!/usr/bin/env python3
"""Build thesis PDFs with embedded figures and tables.

Reads thesis markdown files, replaces figure placeholders with actual
image references, embeds CSV table data, and generates PDFs via pandoc+typst.

Usage:
    python scripts/build_thesis_pdf.py
"""

from __future__ import annotations

import csv
import re
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
THESIS_DIR = PROJECT_ROOT / "thesis"
FIGURES_DIR = PROJECT_ROOT / "analysis" / "figures"
TABLES_DIR = PROJECT_ROOT / "analysis" / "tables"
OUTPUT_DIR = PROJECT_ROOT / "thesis" / "pdf"

# Relative path from OUTPUT_DIR to FIGURES_DIR (for typst/pandoc)
# Relative path from project root (typst uses --root=PROJECT_ROOT)
FIGURES_REL = "analysis/figures"

# ---------------------------------------------------------------------------
# Figure mapping: figure reference text → image file
# ---------------------------------------------------------------------------

FIGURE_MAP: dict[str, str] = {
    "campus_graph_overview": "campus_graph_overview.png",
    "gamma_matrix_heatmap": "gamma_matrix_heatmap.png",
    "persona_weight_profiles": "persona_weight_profiles.png",
    "persona_cluster_distribution": "persona_cluster_distribution.png",
    "persona_route_comparison": "persona_route_comparison.png",
    "fig_5_1_persona_radar": "fig_5_1_persona_radar.png",
    "fig_5_2_alignment_by_cluster": "fig_5_2_alignment_by_cluster.png",
    "fig_5_3_time_alignment_boxplot": "fig_5_3_time_alignment_boxplot.png",
    "fig_5_4_fleet_idle_heatmap": "fig_5_4_fleet_idle_heatmap.png",
    "fig_5_5_congestion_comparison": "fig_5_5_congestion_comparison.png",
    "fig_6_1_deviation_boxplot": "fig_6_1_deviation_boxplot.png",
    "fig_6_2_sus_violin": "fig_6_2_sus_violin.png",
    "fig_6_3_nps_stacked": "fig_6_3_nps_stacked.png",
    "fig_6_4_commercial_radar": "fig_6_4_commercial_radar.png",
    "fig_6_5_satisfaction_bars": "fig_6_5_satisfaction_bars.png",
    "fig_7_3_1_diversity_comparison": "fig_7_3_1_diversity_comparison.png",
    "fig_7_3_2_diversity_by_cluster": "fig_7_3_2_diversity_by_cluster.png",
    "fig_7_4_serendipity": "fig_7_4_serendipity.png",
    "fig_7_5_1_bidding_radar": "fig_7_5_1_bidding_radar.png",
    "fig_9_1_synthesis_satisfaction": "fig_9_1_synthesis_satisfaction.png",
    "fig_9_2_calibration_comparison": "fig_9_2_calibration_comparison.png",
    "baseline_vs_persona_comparison": "baseline_vs_persona_comparison.png",
    "alignment_by_cluster": "alignment_by_cluster.png",
    "persona_cluster_pairplot": "persona_cluster_pairplot.png",
    "campus_scenic_scores": "campus_scenic_scores.png",
    "campus_network_graph": "campus_network_graph.png",
    "campus_network_zoomed": "campus_network_zoomed.png",
    "elevation_alignment_comparison": "elevation_alignment_comparison.png",
    # v3 multi-modal + real data figures
    "fig_mesa_mode_split": "fig_mesa_mode_split.png",
    "fig_mesa_alignment_comparison": "fig_mesa_alignment_comparison.png",
    "fig_mesa_co2_time_tradeoff": "fig_mesa_co2_time_tradeoff.png",
    "fig_mesa_alignment_distribution": "fig_mesa_alignment_distribution.png",
    "fig_mesa_mode_radar": "fig_mesa_mode_radar.png",
    "fig_real_vs_synthetic_traits": "fig_real_vs_synthetic_traits.png",
    "fig_real_vs_synthetic_archetypes": "fig_real_vs_synthetic_archetypes.png",
    "fig_real_mode_preferences": "fig_real_mode_preferences.png",
    "fig_real_vs_synthetic_means": "fig_real_vs_synthetic_means.png",
    "fig_trait_mode_correlation_heatmap": "fig_trait_mode_correlation_heatmap.png",
    "fig_delta_validation": "fig_delta_validation.png",
    "fig_bogazici_calibrated_alignment": "fig_bogazici_calibrated_alignment.png",
    "fig_bogazici_calibrated_mode_split": "fig_bogazici_calibrated_mode_split.png",
    "fig_multimodal_mode_split": "fig_multimodal_mode_split.png",
    "fig_multimodal_co2_comparison": "fig_multimodal_co2_comparison.png",
    "fig_multimodal_mode_radar": "fig_multimodal_mode_radar.png",
    "fig_multimodal_personality_mode_heatmap": "fig_multimodal_personality_mode_heatmap.png",
}

# ---------------------------------------------------------------------------
# Table mapping: table reference → CSV file
# ---------------------------------------------------------------------------

TABLE_CSV_MAP: dict[str, str] = {
    "table_5_1": "table_5_1_experiment1.csv",
    "table_5_1_significance": "table_5_1_significance.csv",
    "table_6_1": "table_6_1_field_results.csv",
    "table_6_2": "table_6_2_commercial.csv",
    "table_7_5": "table_7_5_bidding.csv",
    "table_9_1": "table_9_1_synthesis.csv",
    "table_9_2": "table_9_2_calibration.csv",
    "table_exp2": "table_exp2_fleet.csv",
    "table_exp3": "table_exp3_congestion.csv",
    "table_elevation": "table_elevation_comparison.csv",
}


def csv_to_markdown(csv_path: Path) -> str:
    """Convert a CSV file to a markdown table."""
    with open(csv_path) as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return ""

    header = rows[0]
    lines = ["| " + " | ".join(header) + " |"]
    lines.append("| " + " | ".join(["---"] * len(header)) + " |")
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)


def embed_figures(text: str) -> str:
    """Replace figure placeholder lines with actual image embeds."""
    # Pattern: **Figure X.Y: caption.** See `analysis/figures/filename.png`.
    pattern = r"\*\*(?:Figure\s+[\d.]+:\s+)(.+?)\.\*\*\s+See\s+`analysis/figures/(\w+\.png)`\."

    def replace_fig(match: re.Match) -> str:
        caption = match.group(1).strip()
        filename = match.group(2)
        img_path = FIGURES_DIR / filename
        if img_path.exists():
            return f"![{caption}]({FIGURES_REL}/{filename})"
        return match.group(0)  # keep original if file not found

    return re.sub(pattern, replace_fig, text)


def embed_figure_refs(text: str) -> str:
    """Also embed any `[Figure X.Y: ...]` style placeholders from chapters."""
    pattern = (
        r"\*\*\[(?:Figure\s+[\d.]+:\s+)(.+?)\]\*\*\s*\n\s*See\s+`analysis/figures/(\w+\.png)`\."
    )

    def replace_fig(match: re.Match) -> str:
        caption = match.group(1).strip()
        filename = match.group(2)
        img_path = FIGURES_DIR / filename
        if img_path.exists():
            return f"![{caption}]({FIGURES_REL}/{filename})"
        return match.group(0)

    return re.sub(pattern, replace_fig, text)


def append_all_figures_section(text: str) -> str:
    """Add an appendix section with all generated figures."""
    section = "\n\n---\n\n# Appendix: All Generated Figures\n\n"

    # Group figures by chapter
    chapter_figures = {
        "Chapter 3 — System Architecture": [
            ("Campus Graph Overview", "campus_graph_overview.png"),
            ("Campus Network Graph", "campus_network_graph.png"),
            ("Campus Network (Zoomed)", "campus_network_zoomed.png"),
            ("Campus Scenic Scores", "campus_scenic_scores.png"),
            ("Gamma Matrix Heatmap", "gamma_matrix_heatmap.png"),
            ("Persona Weight Profiles", "persona_weight_profiles.png"),
            ("Persona Cluster Distribution", "persona_cluster_distribution.png"),
            ("Persona Cluster Pairplot", "persona_cluster_pairplot.png"),
            ("Persona Route Comparison", "persona_route_comparison.png"),
        ],
        "Chapter 5 — Simulation Experiments": [
            ("Baseline vs Persona Comparison", "baseline_vs_persona_comparison.png"),
            ("Alignment by Cluster", "alignment_by_cluster.png"),
            ("Elevation Alignment Comparison (v2)", "elevation_alignment_comparison.png"),
            ("Persona Radar (Fig 5.1)", "fig_5_1_persona_radar.png"),
            ("Alignment by Cluster (Fig 5.2)", "fig_5_2_alignment_by_cluster.png"),
            ("Time-Alignment Boxplot (Fig 5.3)", "fig_5_3_time_alignment_boxplot.png"),
            ("Fleet Idle Heatmap (Fig 5.4)", "fig_5_4_fleet_idle_heatmap.png"),
            ("Congestion Comparison (Fig 5.5)", "fig_5_5_congestion_comparison.png"),
        ],
        "Chapter 6 — Field Pilot Study": [
            ("Deviation Boxplot (Fig 6.1)", "fig_6_1_deviation_boxplot.png"),
            ("SUS Violin Plot (Fig 6.2)", "fig_6_2_sus_violin.png"),
            ("NPS Stacked Bar (Fig 6.3)", "fig_6_3_nps_stacked.png"),
            ("Commercial Radar (Fig 6.4)", "fig_6_4_commercial_radar.png"),
            ("Satisfaction Bars (Fig 6.5)", "fig_6_5_satisfaction_bars.png"),
        ],
        "Chapter 7 — Discussion & Future Work": [
            ("Diversity Comparison (Fig 7.3.1)", "fig_7_3_1_diversity_comparison.png"),
            ("Diversity by Cluster (Fig 7.3.2)", "fig_7_3_2_diversity_by_cluster.png"),
            ("Serendipity Engine (Fig 7.4)", "fig_7_4_serendipity.png"),
            ("Bidding Radar (Fig 7.5.1)", "fig_7_5_1_bidding_radar.png"),
        ],
        "Chapter 9 — Synthesis": [
            ("Synthesis Satisfaction (Fig 9.1)", "fig_9_1_synthesis_satisfaction.png"),
            ("Calibration Comparison (Fig 9.2)", "fig_9_2_calibration_comparison.png"),
        ],
    }

    for chapter_title, figs in chapter_figures.items():
        section += f"\n## {chapter_title}\n\n"
        for caption, filename in figs:
            img_path = FIGURES_DIR / filename
            if img_path.exists():
                section += f"![{caption}]({FIGURES_REL}/{filename})\n\n"

    return text + section


def append_all_tables_section(text: str) -> str:
    """Add an appendix section with all CSV tables."""
    section = "\n\n---\n\n# Appendix: All Statistical Tables\n\n"

    table_labels = {
        "table_5_1_experiment1.csv": "Table 5.1: Experiment 1 — Baseline vs Persona-Weighted Routing",
        "table_5_1_significance.csv": "Table 5.1b: Significance Summary",
        "table_exp2_fleet.csv": "Table 5.2: Experiment 2 — Fleet Rebalancing",
        "table_exp3_congestion.csv": "Table 5.3: Experiment 3 — Behavioral Load Balancing",
        "table_7_5_bidding.csv": "Table 5.4: M2M Vehicle Bidding Strategy Comparison",
        "table_6_1_field_results.csv": "Table 6.1: Field Study Results Summary",
        "table_6_2_commercial.csv": "Table 6.2: Commercial Viability Items",
        "table_9_1_synthesis.csv": "Table 9.1: Cross-Experiment Synthesis",
        "table_9_2_calibration.csv": "Table 9.2: Calibration Comparison",
        "table_elevation_comparison.csv": "Table 5.5: Elevation Comparison — Flat vs SRTM DEM (v2)",
    }

    for filename, label in table_labels.items():
        csv_path = TABLES_DIR / filename
        if csv_path.exists():
            section += f"### {label}\n\n"
            section += csv_to_markdown(csv_path)
            section += "\n\n"

    return text + section


def strip_manual_toc(text: str) -> str:
    """Remove the manually-written Table of Contents section.

    Pandoc generates its own ToC via --toc, so the manual one causes
    broken cross-reference links in typst.
    """
    # Remove everything between "## Table of Contents" and the next "---"
    # or the next "# Chapter" heading
    pattern = r"## Table of Contents\n.*?(?=\n---\n\n# Chapter|\n# Chapter)"
    text = re.sub(pattern, "", text, flags=re.DOTALL)
    # Also remove "List of Figures" and "List of Tables" manual sections
    pattern2 = r"## List of (?:Figures|Tables)\n.*?(?=\n---\n|\n# Chapter)"
    text = re.sub(pattern2, "", text, flags=re.DOTALL)
    return text


def build_enhanced_markdown(input_path: Path) -> str:
    """Read markdown, embed figures and tables, return enhanced content."""
    text = input_path.read_text(encoding="utf-8")
    text = strip_manual_toc(text)
    text = embed_figures(text)
    text = embed_figure_refs(text)
    text = append_all_tables_section(text)
    text = append_all_figures_section(text)
    return text


def generate_pdf(md_path: Path, output_path: Path, title: str) -> bool:
    """Generate PDF from markdown via pandoc+typst."""
    cmd = [
        "pandoc",
        str(md_path),
        "-o",
        str(output_path),
        "--pdf-engine=typst",
        f"--metadata=title:{title}",
        "--metadata=author:Çağatay Kenter & Bora Akbaş",
        "--metadata=date:Boğaziçi University — March 2026",
        "--toc",
        "--toc-depth=3",
        "--wrap=auto",
        "--variable=mainfont:Palatino",
        f"--resource-path={FIGURES_DIR}",
        f"--pdf-engine-opt=--root={PROJECT_ROOT}",
    ]

    print(f"  Running: {' '.join(cmd[:6])}...")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    if result.returncode != 0:
        print(f"  ERROR: {result.stderr[:500]}")
        return False

    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"  OK: {output_path.name} ({size_mb:.1f} MB)")
    return True


def main() -> None:
    print("=" * 60)
    print("THESIS PDF BUILDER")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Main thesis with all figures + tables
    print("\n[1/4] Building main thesis PDF...")
    enhanced = build_enhanced_markdown(THESIS_DIR / "thesis-complete.md")
    enhanced_path = OUTPUT_DIR / "_thesis_enhanced.md"
    enhanced_path.write_text(enhanced, encoding="utf-8")
    generate_pdf(
        enhanced_path,
        OUTPUT_DIR / "thesis-complete.pdf",
        "Agent-Based Psychometric Route Optimization",
    )

    # 2. Conference paper — copy to output dir so relative paths work
    print("\n[2/4] Building conference paper PDF...")
    paper_path = THESIS_DIR / "paper-draft.md"
    if paper_path.exists():
        paper_copy = OUTPUT_DIR / "_paper.md"
        paper_copy.write_text(paper_path.read_text(), encoding="utf-8")
        generate_pdf(
            paper_copy,
            OUTPUT_DIR / "paper-draft.pdf",
            "Psychometric Route Optimization: Conference Paper",
        )

    # 3. Defense prep — copy to output dir
    print("\n[3/4] Building defense prep PDF...")
    defense_path = THESIS_DIR / "defense-prep.md"
    if defense_path.exists():
        defense_copy = OUTPUT_DIR / "_defense.md"
        defense_copy.write_text(defense_path.read_text(), encoding="utf-8")
        generate_pdf(
            defense_copy,
            OUTPUT_DIR / "defense-prep.pdf",
            "Thesis Defense Preparation",
        )

    # 4. Standalone figures + tables report
    print("\n[4/4] Building figures & tables report PDF...")
    report = "# Rota Project — Figures & Statistical Tables\n\n"
    report += "**Project:** Agent-Based Psychometric Route Optimization\n\n"
    report += "**Date:** March 2026\n\n"
    report += "---\n\n"
    report = append_all_tables_section(report)
    report = append_all_figures_section(report)
    report_path = OUTPUT_DIR / "_figures_tables.md"
    report_path.write_text(report, encoding="utf-8")
    generate_pdf(
        report_path,
        OUTPUT_DIR / "figures-and-tables.pdf",
        "Rota: All Figures and Statistical Tables",
    )

    # 5. Figures & tables v2 report (includes elevation comparison)
    print("\n[5/8] Building figures & tables v2 PDF...")
    report_v2 = "# Rota Project — Figures & Statistical Tables (v2)\n\n"
    report_v2 += "**Project:** Agent-Based Psychometric Route Optimization\n\n"
    report_v2 += "**Version:** v2 (with elevation, Turkish norms, BFI-2-XS, HMM, longitudinal)\n\n"
    report_v2 += "**Date:** March 2026\n\n"
    report_v2 += "---\n\n"
    report_v2 = append_all_tables_section(report_v2)
    report_v2 = append_all_figures_section(report_v2)
    report_v2_path = OUTPUT_DIR / "_figures_tables_v2.md"
    report_v2_path.write_text(report_v2, encoding="utf-8")
    generate_pdf(
        report_v2_path,
        OUTPUT_DIR / "figures-and-tables-v2.pdf",
        "Rota: All Figures and Statistical Tables (v2)",
    )

    # 6. Thesis v2 with all figures + tables
    print("\n[6/8] Building thesis v2 PDF...")
    thesis_v2_path = THESIS_DIR / "thesis-v2.md"
    if thesis_v2_path.exists():
        enhanced_v2 = build_enhanced_markdown(thesis_v2_path)
        enhanced_v2_path = OUTPUT_DIR / "_thesis_v2.md"
        enhanced_v2_path.write_text(enhanced_v2, encoding="utf-8")
        generate_pdf(
            enhanced_v2_path,
            OUTPUT_DIR / "thesis-v2.pdf",
            "Agent-Based Psychometric Route Optimization (v2)",
        )

    # 7. Paper v2
    print("\n[7/8] Building paper v2 PDF...")
    paper_v2_path = THESIS_DIR / "paper-draft-v2.md"
    if paper_v2_path.exists():
        paper_v2_copy = OUTPUT_DIR / "_paper_v2.md"
        paper_v2_copy.write_text(paper_v2_path.read_text(), encoding="utf-8")
        generate_pdf(
            paper_v2_copy,
            OUTPUT_DIR / "paper-draft-v2.pdf",
            "Psychometric Route Optimization: Conference Paper (v2)",
        )

    # 8. Defense prep v2
    print("\n[8/8] Building defense prep v2 PDF...")
    defense_v2_path = THESIS_DIR / "defense-prep-v2.md"
    if defense_v2_path.exists():
        defense_v2_copy = OUTPUT_DIR / "_defense_v2.md"
        defense_v2_copy.write_text(defense_v2_path.read_text(), encoding="utf-8")
        generate_pdf(
            defense_v2_copy,
            OUTPUT_DIR / "defense-prep-v2.pdf",
            "Thesis Defense Preparation (v2)",
        )

    # 9. Thesis v3 (multi-modal + real data + calibration)
    print("\n[9] Building thesis v3 PDF...")
    thesis_v3_src = THESIS_DIR / "thesis-v2.md"  # v2.md IS v3 content
    if thesis_v3_src.exists():
        enhanced_v3 = build_enhanced_markdown(thesis_v3_src)
        enhanced_v3_path = OUTPUT_DIR / "_thesis_v3.md"
        enhanced_v3_path.write_text(enhanced_v3, encoding="utf-8")
        generate_pdf(
            enhanced_v3_path,
            OUTPUT_DIR / "thesis-v3.pdf",
            "Agent-Based Psychometric Route Optimization (v3)",
        )

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for pdf in sorted(OUTPUT_DIR.glob("*.pdf")):
        size_mb = pdf.stat().st_size / (1024 * 1024)
        print(f"  {pdf.name:40s} {size_mb:.1f} MB")
    print(f"\nAll PDFs saved to: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
