"""Check S7 against original intermediate tables without exporting animal IDs."""
from pathlib import Path
import argparse

import numpy as np
import pandas as pd

from .statistics import nested_endpoint_models

PUBLIC = Path(__file__).resolve().parents[1] / "data/unit_sampling"


def check_rows(name, frame, fields, animal=None):
    public = pd.read_csv(PUBLIC / (name + ".csv"))
    if animal:
        # The original exports number animals in ascending source-ID order.
        codes = {v: f"M{i+1}" for i, v in enumerate(sorted(frame[animal].unique()))}
        frame = frame.assign(mouse=frame[animal].map(codes))
    actual = frame[public.columns].set_index(fields, verify_integrity=True).sort_index()
    expected = public.set_index(fields, verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False, rtol=0, atol=1e-10)
    print(name, len(actual), "derived rows matched")


def check(root):
    blocks = pd.read_csv(root / "Allen/blocks.csv.gz")
    if (blocks.duplicated(["draw", "animal", "area", "pair"]).any()
            or not blocks.groupby(["draw", "animal"]).size().eq(6).all()
            or set(blocks.area) != {"MOs", "ACAd"} or set(blocks.pair) != {0, 1, 2}):
        raise ValueError("Expected two regions and three block pairs per animal and draw")
    means = blocks.drop(columns=["area", "pair"]).groupby(["draw", "animal"], as_index=False).mean()
    check_rows("updating", means, ["draw", "mouse"], "animal")

    region = pd.read_csv(root / "IBL-panel.csv.gz", dtype={"draw": str})
    region = region[region["transform"] == "counts"].copy()
    region["draw"] = region.draw.replace({"legacy": "-1", "full": "0"}).astype("int64")
    check_rows("discrimination", region, ["draw", "area"])

    per = pd.read_csv(root / "DANDI/per-animal.csv")
    check_rows("propagation", per, ["draw", "mouse"], "individual_id")
    data = pd.read_csv(root / "DANDI/differences.csv.gz")
    cov = ["pre", "variability", "covariate_current", "log_count", "local"]
    for draw in (-1, 0):
        g = data[data.draw == draw]
        if g.individual.nunique() != 8 or g.duplicated(["individual", "current"]).any():
            raise ValueError("Invalid animal and current strata")
        fit = nested_endpoint_models(g[cov].values, g[["pr", "info"]].values,
                                     g[["native"]].values, g.ld.values,
                                     g.individual.astype(str).values,
                                     comparison_id="S3_mouse_propagation_delta_C_development",
                                     binary=False, outer_splits=8)
        actual = pd.DataFrame(fit["individual_losses"])
        actual.individual_id = actual.individual_id.astype("int64")
        other = per[per.draw == draw].set_index("individual_id", verify_integrity=True)
        fields = ["MN", "MNG", "MNC", "MNGC", "delta_C", "delta_G"]
        aligned = other.loc[actual.individual_id, fields]
        np.testing.assert_allclose(actual[fields], aligned, rtol=0, atol=1e-9)
        print("draw", draw, "mean delta_C", actual.delta_C.mean(),
              "max error", np.max(np.abs(actual[fields].values - aligned.values)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    check(parser.parse_args().root)
