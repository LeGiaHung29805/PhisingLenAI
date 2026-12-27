"""Reconcile aggregate Kaggle 086 outputs without access to rows or estimators."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from .history_082 import read, require, validate_files
from .report_085 import DIR as PREV, COUNTS, RATES, csv

DIR = Path("reports/kaggle-086")
KEY = ["family", "indicator"]


def reconcile(folder=DIR):
    cfg = read(folder / "config086.json")
    ref = read(PREV / "config085.json")
    require(validate_files(PREV) == 20, "085 archive")
    require(cfg["pins"] == 75 and cfg["held_rows"] == 54445 and cfg["source_checks"] == 10889
            and cfg["source_mismatches"] == cfg["fits"] == 0 and cfg["selected"] == 179
            and cfg["epochs"] is None and cfg["replay"] == ref["code"]
            and cfg["snapshot"] == read(folder / "snapshot086.json")
            and all(cfg[k] == ref[k] for k in ("files", "revision", "split_hash", "source")),
            "unverified source, labels, pins or version")
    log = "".join(row.get("data", "") for row in read(folder/"kaggle-log.json"))
    require("DONE" in log and log.count("CHECKED ") == 25 and "179 target rows" in log,
            "missing Kaggle checks")
    for tag in ("splits", "replay", "persistent"):
        pd.testing.assert_frame_equal(csv(folder, tag), csv(PREV, tag), atol=1e-10, rtol=1e-10)
    keys = ["route", "subset", "seed"]
    old = csv(PREV, "metrics")
    selected = old[old.subset.isin(["all", "html", "https_path", "cell_12", "cell_13"])]
    new = csv(folder, "metrics")
    # Other 085 cohorts lack a class, so pandas infers a nullable decision column.
    decision_types = {col: "boolean" for col in ("pass80","pass90")}
    pd.testing.assert_frame_equal(new.astype(decision_types).set_index(keys).sort_index(),
                                  selected.astype(decision_types).set_index(keys).sort_index())
    flow = csv(folder, "flow").set_index("stage")
    require(flow.loc[["positive", "always_missed", "joint", "far_joint", "cell_12", "cell_13"],
                     "n"].tolist()==[1570,266,193,179,52,127], "085 cohort counts")
    checks = csv(folder, "consistency")
    require(set(checks.key) == {"url_hash","snapshot_id","visible","dom_all","content_hash","final_group"}
            and (checks.target == 179).all() and (checks.target_conflicts <= checks.target_repeated).all()
            and (checks.target_conflicts <= checks.mixed_rows).all(), "label audit")
    stat = csv(folder, "strata")
    require(stat.groupby("cell").miss.sum().to_dict() == {12:52, 13:127}
            and (stat.supported == ((stat.caught_groups >= 5) & (stat.benign_groups >= 5))).all(),
            "missing strata")
    groups = csv(folder, "groups").set_index("arm")
    freq = csv(folder, "frequency")
    cats = csv(folder, "categories")
    src = csv(folder, "evidence")
    require(set(groups.index) == {"miss","caught","benign"} and set(src.arm) == {"miss","caught"},
            "missing arm")
    require(not freq.indicator.str.startswith("target_").any() and not freq.duplicated(["arm"]+KEY).any()
            and (freq.groupby(KEY).size() == 3).all(), "duplicate indicator or label leak")
    for arm, row in groups.iterrows():
        f = freq[freq.arm == arm]
        name = "far_joint" if arm == "miss" else arm
        require(row.n == flow.loc[name,"n"] and row.groups == flow.loc[name,"groups"] and
                (f.n == row.n).all() and (f.groups == row.groups).all() and
                row.covered == stat.loc[stat.supported == 1, arm].sum() and
                (f.supported_n == row.covered).all(), "arm mismatch "+arm)
        require(np.allclose(f.rate, f.hits/row.n) and (f.hits <= row.n).all() and (f.hits >= 0).all()
                and (f.hit_groups <= row.groups).all() and (f.hit_groups <= f.hits).all()
                and f.equal_group_rate.between(0,1).all(), "invalid proportions")
        if row.covered:
            require(f.standardized.between(0,1).all(), "standardization limits")
            if arm == "miss":
                require(np.allclose(f.standardized, f.supported_hits/row.covered), "target weights")
        else:
            require(f.standardized.isna().all(), "missing strata filled")
        a = f[f.family == "BUCKET"].set_index("indicator").hits
        b = cats[cats.arm == arm].set_index("category").n
        require(a.sum() == row.n and a.to_dict() == b.to_dict(), "ambiguous buckets")
        if arm != "benign":
            e = src[src.arm == arm].set_index("evidence")
            require((e.n == row.n).all() and (e.hits <= e.known).all() and
                    e.loc["target_known","hits"] == e.loc["target_on_page","hits"] +
                    e.loc["target_not_on_page","hits"], "metadata audit")
    table = freq.pivot(index=KEY, columns="arm", values="standardized")
    for key in ("caught", "benign"):
        table["difference_vs_"+key+"_pp"] = 100*(table.miss-table[key])
    summary = new.groupby(keys[:-1])[COUNTS+RATES].mean().reset_index()
    return {"summary": summary, "comparison": table.rename_axis(columns=None).reset_index()}


def chart(folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = csv(folder, "frequency")
    rows = [("page_error_or_challenge", "Dấu hiệu lỗi hoặc chặn"),
            ("body_short", "Dưới 50 ký tự trong thân trang"),
            ("input_sensitive", "Mật khẩu, OTP hoặc thẻ"),
            ("sensitive_orphan", "Trường nhạy cảm chưa gắn với form"),
            ("identity_only", "Định danh, chưa thấy trường nhạy cảm"),
            ("no_submit_destination", "Có yêu cầu, thiếu đích gửi rõ ràng"),
            ("request_external", "Đích gửi khai báo khác miền"),
            ("request_event", "Có thuộc tính sự kiện trên form hoặc nút")]
    colors = ["#ab3b20", "#006c63", "#385698"]
    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    fig.subplots_adjust(left=.333, right=.95, top=.715, bottom=.18)
    fig.text(.04, .90, "086    /    Tín hiệu quan sát được trên bản chụp HTML",
             size=18, color="#142c45", weight="bold")
    fig.text(.04, .83, "Tỷ lệ thô theo trang trong tập train thử nghiệm. Hai nhóm đối chứng đã loại nhóm website trùng với 179 ca.",
             color="#334c62", size=10.5)
    arms = [("miss", "Bỏ sót cả 5 lần"), ("caught", "Phát hiện cả 5 lần"), ("benign","Trang hợp lệ")]
    y = np.arange(len(rows))[::-1]
    for i, (arm, label) in enumerate(arms):
        f = data[(data.arm == arm) & (data.family != "BUCKET")].set_index("indicator")
        assert f.index.is_unique
        rates = f.loc[[r[0] for r in rows], "rate"].to_numpy()*100
        fig.text(.04+i*.32, .758, label+"  ·  "+f"{int(f.n.iloc[0]):,}".replace(",", ".")+" trang",
                 color=colors[i], weight="bold", size=11)
        ax.scatter(rates, y+(.18-i*.18), color=colors[i], marker=["o","s","D"][i], s=42, zorder=3)
        if arm == "miss":
            for j, value in enumerate(rates):
                ax.text(value+1.5, y[j]+.18, f"{value:.1f}%".replace(".", ","), color=colors[i],
                        va="center", size=9, weight="bold")
    ax.set_xlim(-2,104)
    ax.set_ylim(-.55,len(rows)-.45)
    ax.set_yticks(y,[r[1] for r in rows], fontsize=10)
    ax.set_xticks(range(0,101,20),[f"{i}%" for i in range(0,101,20)])
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color="#dfe7ed")
    ax.tick_params(length=0, pad=7, colors="#142c45")
    fig.text(.04,.045,"Các dấu hiệu có thể cùng xuất hiện. Đích gửi trong HTML chưa xác nhận được hành vi sau khi trang chạy.",
             size=10, color="#334c62")
    fig.savefig(folder/"diagnostics.png", dpi=140)
    plt.close(fig)


def main():
    check = "--check" in sys.argv
    if check:
        require(validate_files(DIR) >= 18, "missing evidence")
    for key, frame in reconcile().items():
        if check:
            pd.testing.assert_frame_equal(frame, csv(DIR,key), check_dtype=False, rtol=1e-10, atol=1e-10)
        else:
            frame.to_csv(DIR/(key+".csv"), index=False, lineterminator="\n")
    if not check:
        chart(DIR)
    print("086 OK | 10,889 source labels | 75 pins | 54,445 held | 179 persistent misses")


if __name__ == "__main__":
    main()
