import math
from collections.abc import Callable
from pathlib import Path

import matplotlib
import matplotlib.axes
import matplotlib.figure
import matplotlib.pyplot as plt
from Bio import SeqIO
from Bio.SeqUtils import gc_fraction
from loguru import logger

from src.utils.abc import Runnable
from src.utils.schemas import GenomeVizConfig

_DEFAULT_COLOR = "#9CA3AF"
_ARC_RESOLUTION = 60

# phynteny > phold > pharokka (most -> least annotated)
_GBK_SEARCH_DIRS = [Path("output/phynteny"), Path("output/phold"), Path("output/pharokka")]
_GBK_FALLBACK = ["phynteny.gbk", "phold.gbk", "pharokka.gbk"]


class GenomeVizRunner(Runnable):
    def __init__(self, config: GenomeVizConfig) -> None:
        self.config = config

    def _resolve_color(self, category: str | None) -> str:
        if not category:
            return _DEFAULT_COLOR
        return self.config.phrog_colors.get(category.lower().strip(), _DEFAULT_COLOR)

    def _find_best_gbk(self, stem: str) -> Path | None:
        for search_dir, filename in zip(_GBK_SEARCH_DIRS, _GBK_FALLBACK):
            candidate = search_dir / stem / filename
            if candidate.exists() and candidate.stat().st_size > 0:
                return candidate
        return None

    def _collect_stems(self) -> set[str]:
        stems: set[str] = set()
        for search_dir in _GBK_SEARCH_DIRS:
            if not search_dir.exists():
                continue
            for child in search_dir.iterdir():
                if child.is_dir():
                    stems.add(child.name)
        return stems

    def _outputs_present(self, outdir: Path) -> bool:
        return (outdir / "genome_map.png").exists()

    def _parse_gbk(self, gbk_path: Path) -> tuple[int, float, list[dict], list[float], list[float]]:
        with gbk_path.open(encoding="utf-8") as fh:
            rec = next(SeqIO.parse(fh, "genbank"), None)
        if rec is None:
            raise ValueError(f"No records found in {gbk_path}")

        seq = str(rec.seq).upper()
        genome_length = len(seq)
        gc_percent = round(gc_fraction(seq) * 100, 2)

        features: list[dict] = []
        for feat in rec.features:
            if feat.type != "CDS":
                continue
            category = (
                feat.qualifiers.get("phrog_category", [None])[0]
                or feat.qualifiers.get("function", [None])[0]
            )
            features.append({
                "start": int(feat.location.start),
                "end": int(feat.location.end),
                "strand": feat.location.strand if feat.location.strand is not None else 1,
                "color": self._resolve_color(category),
            })

        window = max(1000, genome_length // 200)
        step = max(500, genome_length // 300)
        gc_content: list[float] = []
        gc_skew: list[float] = []

        for pos in range(0, genome_length, step):
            w = seq[pos : pos + window]
            if len(w) < 10:
                break
            g = w.count("G")
            c = w.count("C")
            total = len(w)
            gc_content.append((g + c) / total if total else 0.0)
            gc_skew.append((g - c) / (g + c) if (g + c) > 0 else 0.0)

        return genome_length, gc_percent, features, gc_content, gc_skew

    def _draw(
        self,
        genome_length: int,
        gc_percent: float,
        features: list[dict],
        gc_content: list[float],
        gc_skew: list[float],
        out_png: Path,
    ) -> matplotlib.figure.Figure:
        bg = self.config.bg_color
        fig = plt.figure(figsize=(10, 10), facecolor=bg)
        ax = fig.add_subplot(111, facecolor=bg)
        ax.set_aspect("equal")
        ax.axis("off")

        cx, cy = 0.0, 0.0

        def bp_to_angle(bp: int) -> float:
            return (bp / genome_length) * 2 * math.pi - math.pi / 2

        r_fwd_outer, r_fwd_inner = 0.80, 0.72
        r_rev_outer, r_rev_inner = 0.70, 0.62
        r_gc_center, r_gc_amp = 0.52, 0.07
        r_skew_center, r_skew_amp = 0.40, 0.06

        for r, lw, color in [
            (r_fwd_outer, 0.6, "#334155"),
            (r_rev_inner, 0.4, "#1e293b"),
            (r_gc_center, 0.4, "#1e293b"),
            (r_skew_center, 0.4, "#1e293b"),
        ]:
            ax.add_patch(plt.Circle((cx, cy), r, fill=False, edgecolor=color, linewidth=lw))

        self._draw_cds(ax, cx, cy, features, genome_length, bp_to_angle,
                       r_fwd_outer, r_fwd_inner, r_rev_outer, r_rev_inner)
        self._draw_gc_content(ax, cx, cy, gc_content, r_gc_center, r_gc_amp)
        self._draw_gc_skew(ax, cx, cy, gc_skew, r_skew_center, r_skew_amp)
        self._draw_ticks(ax, cx, cy, genome_length, bp_to_angle, r_fwd_outer)

        kb_label = f"{genome_length / 1000:.1f} kb"
        ax.text(cx, cy + 0.04, kb_label, ha="center", va="center",
                fontsize=11, fontweight="bold", color="#94a3b8", fontfamily="monospace")
        ax.text(cx, cy - 0.04, f"GC {gc_percent}%", ha="center", va="center",
                fontsize=6, color="#475569", fontfamily="monospace")

        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.15, 1.15)

        out_png.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(str(out_png), dpi=self.config.dpi, bbox_inches="tight",
                    facecolor=bg, edgecolor="none")
        return fig

    def _draw_arc_polygon(self, ax: matplotlib.axes.Axes, cx: float, cy: float,
                          a_start: float, a_end: float, r_out: float, r_in: float,
                          facecolor: str, edgecolor: str,
                          linewidth: float = 0.2, alpha: float = 0.9) -> None:
        if a_end < a_start:
            a_end += 2 * math.pi
        angles = [a_start + (a_end - a_start) * i / _ARC_RESOLUTION
                  for i in range(_ARC_RESOLUTION + 1)]
        xs = ([cx + r_out * math.cos(a) for a in angles]
              + [cx + r_in * math.cos(a) for a in reversed(angles)])
        ys = ([cy + r_out * math.sin(a) for a in angles]
              + [cy + r_in * math.sin(a) for a in reversed(angles)])
        ax.add_patch(plt.Polygon(
            list(zip(xs, ys)), closed=True,
            facecolor=facecolor, edgecolor=edgecolor,
            linewidth=linewidth, alpha=alpha,
        ))

    def _draw_cds(self, ax: matplotlib.axes.Axes, cx: float, cy: float,
                  features: list[dict], genome_length: int,
                  bp_to_angle: Callable[[int], float],
                  r_fwd_outer: float, r_fwd_inner: float,
                  r_rev_outer: float, r_rev_inner: float) -> None:
        bg = self.config.bg_color
        for feat in features:
            a_start = bp_to_angle(feat["start"])
            a_end = bp_to_angle(feat["end"])
            if feat["strand"] == 1:
                r_out, r_in = r_fwd_outer, r_fwd_inner
            else:
                r_out, r_in = r_rev_outer, r_rev_inner
            self._draw_arc_polygon(ax, cx, cy, a_start, a_end, r_out, r_in,
                                   facecolor=feat["color"], edgecolor=bg)

    def _draw_gc_content(self, ax: matplotlib.axes.Axes, cx: float, cy: float,
                         gc_content: list[float], r_center: float, r_amp: float) -> None:
        n = len(gc_content)
        if n < 2:
            return
        mean_gc = sum(gc_content) / n
        above_color = self.config.gc_content_above_color
        below_color = self.config.gc_content_below_color

        for i in range(n):
            a1 = -math.pi / 2 + (i / n) * 2 * math.pi
            a2 = -math.pi / 2 + ((i + 1) / n) * 2 * math.pi
            val = gc_content[i] - mean_gc
            r_edge = r_center + abs(val) * r_amp * 4
            r_edge = min(r_edge, r_center + r_amp)
            color = above_color if val >= 0 else below_color

            angles = [a1 + (a2 - a1) * j / 8 for j in range(9)]
            xs = ([cx + r_edge * math.cos(a) for a in angles]
                  + [cx + r_center * math.cos(a) for a in reversed(angles)])
            ys = ([cy + r_edge * math.sin(a) for a in angles]
                  + [cy + r_center * math.sin(a) for a in reversed(angles)])
            ax.add_patch(plt.Polygon(
                list(zip(xs, ys)), closed=True,
                facecolor=color, edgecolor="none", alpha=0.7,
            ))

    def _draw_gc_skew(self, ax: matplotlib.axes.Axes, cx: float, cy: float,
                      gc_skew: list[float], r_center: float, r_amp: float) -> None:
        n = len(gc_skew)
        if n < 2:
            return
        pos_color = self.config.gc_skew_positive_color
        neg_color = self.config.gc_skew_negative_color

        for i in range(n):
            a1 = -math.pi / 2 + (i / n) * 2 * math.pi
            a2 = -math.pi / 2 + ((i + 1) / n) * 2 * math.pi
            val = gc_skew[i]
            r_edge = r_center + val * r_amp * 3
            r_edge = max(r_center - r_amp, min(r_center + r_amp, r_edge))
            color = pos_color if val >= 0 else neg_color

            angles = [a1 + (a2 - a1) * j / 8 for j in range(9)]
            xs = ([cx + r_edge * math.cos(a) for a in angles]
                  + [cx + r_center * math.cos(a) for a in reversed(angles)])
            ys = ([cy + r_edge * math.sin(a) for a in angles]
                  + [cy + r_center * math.sin(a) for a in reversed(angles)])
            ax.add_patch(plt.Polygon(
                list(zip(xs, ys)), closed=True,
                facecolor=color, edgecolor="none", alpha=0.5,
            ))

    def _draw_ticks(self, ax: matplotlib.axes.Axes, cx: float, cy: float,
                    genome_length: int, bp_to_angle: Callable[[int], float],
                    r_outer: float) -> None:
        tick_step_kb = max(5, round(genome_length / 8 / 5000) * 5)
        tick_step = tick_step_kb * 1000

        for bp in range(0, genome_length, tick_step):
            a = bp_to_angle(bp)
            r1, r2 = r_outer + 0.01, r_outer + 0.04
            ax.plot(
                [cx + r1 * math.cos(a), cx + r2 * math.cos(a)],
                [cy + r1 * math.sin(a), cy + r2 * math.sin(a)],
                color="#64748b", linewidth=0.8,
            )
            r_lbl = r_outer + 0.08
            label = "0 kb" if bp == 0 else f"{bp // 1000} kb"
            ax.text(
                cx + r_lbl * math.cos(a), cy + r_lbl * math.sin(a),
                label, ha="center", va="center",
                fontsize=5.5, color="#64748b", fontfamily="monospace",
            )

    def run(self) -> dict[str, matplotlib.figure.Figure]:
        logger.info("Running GenomeViz...")
        stems = self._collect_stems()
        if not stems:
            logger.warning("No genome directories found in output paths.")
            return {}

        figures: dict[str, matplotlib.figure.Figure] = {}
        logger.info(f"Genome visualisation: {len(stems)} genome(s) found.")

        for stem in sorted(stems):
            outdir = self.config.output_dir / stem
            if not self.config.force and self._outputs_present(outdir):
                logger.info(f"Skipping {stem}: outputs already present.")
                continue

            gbk = self._find_best_gbk(stem)
            if gbk is None:
                logger.warning(f"No GBK found for {stem}, skipping.")
                continue

            logger.info(f"Drawing genome map for {stem} <- {gbk.name}")
            try:
                genome_length, gc_percent, features, gc_content, gc_skew = self._parse_gbk(gbk)
                fig = self._draw(genome_length, gc_percent, features, gc_content, gc_skew,
                                 outdir / "genome_map.png")
                figures[stem] = fig
                logger.success(f"Completed: {stem} ({len(features)} CDS features)")
            except Exception as e:
                logger.error(f"Failed for {stem}: {e}")

        logger.success("GenomeViz complete.")
        return figures


if __name__ == "__main__":
    config = GenomeVizConfig(force=True)
    r = GenomeVizRunner(config=config)
    figures = r.run()
    # for stem, fig in figures.items():
    #     fig.show()
    # if figures:
    #     plt.show()
