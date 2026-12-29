"""Render the 21 NMAS panels from curated CSVs. Original exports stay untouched."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from analysis import OUT, full_dose, source, verify

BLUE, TEAL, RED = "#265781", "#008577", "#ba522f"
plt.rcParams.update({"axes.spines.right":False, "axes.spines.top":False,
                     "font.size":9, "svg.fonttype":"none", "svg.hashsalt":"NMAS"})
TITLES = [
    "Awake and anaesthetized mice", "Recovery in the three-state subset",
    "Regional changes in net response (Hz)", "Adjusted firing-rate contrasts (Hz)",
    "Local decoding and remote prediction", "Recovery on separate scales",
    "Operation controls", "Thinning as a firing-rate control",
    "Which mechanisms can the simulation distinguish?", "Sensitivity to comparator choice",
    "Five operations and their observation units", "Training and representation geometry",
    "Full-dose perturbations", "Rescue and biological prediction",
    "Local removal minus equal-rank random removal",
    "Five studies and their analysis units", "Visual transfer · same ten people",
    "Action selection · comparator sensitivity", "Readout rescue with communication cut",
    "Joint calibration and evaluation", "Held architecture · 10 paired seeds per operation",
]


def forest(ax, d, labels, title):
    for j, r in enumerate(d.itertuples()):
        ax.hlines(j, r.lo, r.hi, color=BLUE, linewidth=2)
        ax.plot(r.change, j, "o", color=RED, ms=5)
    ax.set_yticks(range(len(d)), labels)
    ax.invert_yaxis()
    ax.axvline(0, ls=":", color="grey")
    ax.set_title(title, loc="left")


def panels(n, width=12, height=4.5):
    fig, axes = plt.subplots(1, n, figsize=(width,height), layout="constrained", squeeze=False)
    return fig, axes[0]


def draw(i):
    d = source(i)
    if i in (1,2):
        fig, axes = panels(3)
        for ax, metric in zip(axes, ["pre","post","net"]):
            m = d[d.metric == metric][["awake","isoflurane","recovery"][:i+1]]
            ax.plot(m.T, color="#aabbc5", lw=.85)
            ax.plot(m.mean(), "o-", color=TEAL, lw=2.8)
            ax.set_title(f"{metric} (Hz) · {len(m)} mice")
    elif i in (3,4,5,8,10,15):
        if i in (3,4):
            groups = list(d.groupby("contrast", sort=False))
            labels = d["scope" if i==3 else "metric"] + "   n=" + d.n.astype(int).astype(str)
        elif i == 5:
            groups, labels = list(d.groupby("family", sort=False)), d.metric
        elif i == 8:
            groups = [("MOs decoding", d.iloc[:6]), ("LD prediction", d.iloc[6:])]
            labels = d.label
        elif i == 10:
            groups = [("Comparator",d.iloc[:9]),("Trials and strength", d.iloc[9:])]
            labels = d.label
        else:
            groups = list(d.groupby("metric",sort=False))
            labels = d.model.str[8:] + " / " + d.task
        fig, axes = panels(len(groups), 14 if i in (8,15) else 12, 5)
        for ax,(title,part) in zip(axes,groups):
            forest(ax,part,labels.loc[part.index],title.replace("_"," "))
    elif i == 6:
        fig, (a,b) = panels(2)
        forest(a,d.iloc[:3],d.contrast.iloc[:3],"Mouse post-stimulus change (Hz)")
        row = d.iloc[-1]
        b.bar(["Intact","Cut","Align","Linear","Reconnect"],row[["A","B","C1","C2","E"]].values,color=TEAL)
        b.set(ylabel="Accuracy (%)",title="GRU · maintenance",ylim=(0,100))
    elif i == 7:
        fig, (a,b) = panels(2)
        a.plot(d.dropna(subset=["target"])[["target","held"]].T.values,"o-",color=BLUE,alpha=.6)
        a.set_xticks([0,1],["Same operation","Other · held mouse excluded"])
        a.set_ylabel("Geometry correlation")
        m = d.dropna(subset=["change"])
        forest(b,m,m.operation,"Trained minus random features")
    elif i == 9:
        fig,(a,b) = panels(2,13,6)
        labels = [x.replace("covariance_matched_information_loss","matched loss").replace("_"," ") for x in d.scenario]
        m = d[["to_"+x for x in d.scenario]].div(d.datasets,axis=0)
        image = a.imshow(m,cmap="Blues",vmin=0,vmax=1)
        a.set_xticks(range(len(m)),labels,rotation=50,ha="right")
        a.set_yticks(range(len(m)),labels)
        a.set(xlabel="Predicted scenario",ylabel="Simulated scenario")
        fig.colorbar(image,ax=a,shrink=.68)
        b.scatter(d.coverage,range(len(m)),color=RED)
        b.set_yticks(range(len(m)),labels)
        b.axvline(.95,color="grey",ls=":")
        b.invert_yaxis()
        b.set_xlabel("Interval coverage")
    elif i == 11:
        fig,(a,) = panels(1,12,3)
        a.axis("off")
        for j,r in enumerate(d.itertuples()):
            for pos,txt in zip([.02,.24,.47,.88],[r.action.replace("_"," "),r.system,r.contrast,
                                                  "Complete" if r.primary_complete else "Partial"]):
                a.text(pos,.86-.18*j,txt,color=BLUE if pos<.88 else RED,fontsize=11)
    elif i == 12:
        fig,axes = panels(2)
        for ax,x,y,title in zip(axes,["terminal_accuracy_untrained","random"],["terminal_accuracy_final","rho"],
                                 ["Task accuracy","Geometry correlation"]):
            for family,g in d.groupby("family"):
                ax.scatter(g[x],g[y],s=12,alpha=.62,label=family)
            bounds = [d[[x,y]].min().min(),d[[x,y]].max().max()]
            ax.plot(bounds,bounds,"--",color="grey")
            ax.set(xlabel="Untrained" if y!="rho" else "Random features",ylabel="Trained",title=title)
        axes[0].legend(fontsize=8)
    elif i == 13:
        fig,axes = panels(3,13)
        for ax,k in zip(axes,["task_accuracy","readable","coordination"]):
            for (fam,task),g in full_dose().groupby(["family","task"]):
                m = g.groupby("arm")[k].mean()
                ax.plot(["Intact","Random","Local","Cut"],m[["none","random","span","exchange"]],
                        marker="o",label=fam[8:]+" "+task)
            ax.set_title(k.replace("_"," "))
        axes[0].legend(fontsize=8)
    elif i == 14:
        fig,(a,b) = panels(2,13,5)
        for (fam,task),g in d[d.panel=="A"].groupby(["family","task"]):
            a.plot(["Intact","Cut","Sham","Readout","Reconnect"],g[["A","B","D2","C2","E"]].mean(),
                   marker="o",label=fam[8:]+" "+task)
        a.legend(fontsize=8)
        a.set_ylabel("Model accuracy (%)")
        for offset,(label,g) in enumerate(d[d.panel=="B"].groupby("measure",sort=False)):
            x = np.arange(len(g)) + (offset-1)*.18
            lo,hi = np.array(g.ci95.map(json.loads).tolist()).T
            b.vlines(x,lo,hi,color=[RED,TEAL,BLUE][offset])
            b.scatter(x,g.mean_effect,label=label,color=[RED,TEAL,BLUE][offset])
            b.set_xticks(range(len(g)),g.site+" "+g.code.astype(int).astype(str),rotation=30,ha="right")
        b.axhline(0,color="grey",ls=":")
        b.set_ylabel("Biological prediction gain")
        b.legend()
    elif i == 16:
        fig, (ax,) = panels(1, 13, 4)
        ax.axis("off")
        table = ax.table(cellText=d.values, colLabels=d.columns, cellLoc="left",
                         colLoc="left", loc="center", bbox=[0, .03, 1, .92])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        for (row, col), cell in table.get_celld().items():
            cell.set_edgecolor("white")
            cell.set_facecolor(BLUE if row == 0 else ("#eaf3f7" if row % 2 else "#f5f8fa"))
            if not row:
                cell.set_text_props(color="white", weight="bold")
    elif i == 17:
        # Rho is dimensionless and must never share the error-reduction axis.
        fig, axes = panels(2, 12, 3.8)
        for ax, mask, title in zip(axes, [d.measure != "rho", d.measure == "rho"],
                                   ["Prediction error reduction", "Rank correlation (ρ)"]):
            a = d[mask].rename(columns={"mean_effect":"change"})
            labels = a.monkey + a.measure.map({"gain":"  vs image baseline",
                                                "specific":"  vs shuffled identity", "rho":"  ρ"})
            forest(ax, a, labels, title)
            ax.tick_params(axis="x", labelsize=8)
            ax.locator_params(axis="x", nbins=5)
            ax.set_xlabel("Estimate and 95% interval")
    elif i == 18:
        fig, (a, b) = panels(2, 13, 4.8)
        counts = d[d.source == "counts"]
        for k, field in enumerate(["anchors", "joint", "ties"]):
            a.barh(np.arange(len(counts))+(k-1)*.23, counts[field], height=.21,
                   label=["All", "Both 80–90%", "Tied"][k], color=[BLUE, TEAL, RED][k])
        a.set_yticks(range(len(counts)), counts.panel)
        a.legend(ncols=3, loc="upper center", bbox_to_anchor=(.5,-.10))
        a.set_title("Model counts by stimulus level")
        effects = d[d.source != "counts"]
        forest(b, effects, effects.label, "Same minus competing task (Δρ)")
    elif i == 19:
        fig, axes = plt.subplots(2, 2, figsize=(12, 7), layout="constrained")
        for ax, ((family, task), rows) in zip(axes.flat, d.groupby(["family", "task"])):
            labels = {"A":"Intact","B":"Cut","C1":"Align","C2":"Linear","D2":"Sham","E":"Restore"}
            names = [k for k in labels if rows[k].notna().any()]
            ax.plot(rows[names].values.T, color="#acc0c9", lw=.7, alpha=.7)
            ax.plot(rows[names].mean().values, color=TEAL, marker="o", lw=2)
            ax.set_xticks(range(len(names)), [labels[k] for k in names])
            ax.set(ylim=(-2,103), ylabel="Correct (%)", title=f"{family[8:].upper()} · {task} · {len(rows)} seeds")
    elif i == 20:
        fig, (a, b) = panels(2, 12, 5)
        for (family, task), g in d.groupby(["family", "task"]):
            a.scatter(g.norm_gap, g.var_gap, s=18, label=family[8:].upper()+" "+task)
        a.legend(fontsize=8)
        a.set(xlabel="Displacement imbalance", ylabel="Variance imbalance")
        b.scatter(d.max_gap, d.held_max, c=np.where(d.passes, RED, BLUE), s=20)
        b.set(xlabel="Largest calibration imbalance", ylabel="Largest evaluation imbalance")
        for ax in (a,b):
            ax.axvline(.10, ls=":", color="grey")
            ax.axhline(.10, ls=":", color="grey")
    elif i == 21:
        fig, axes = plt.subplots(2,2,figsize=(11,7), layout="constrained")
        for ax, (metric, g) in zip(axes.flat, d.groupby("metric")):
            forest(ax, g, g.operation.str.replace("_", " "), metric.capitalize())
    fig.suptitle(f"F{i}    {TITLES[i-1]}",fontsize=14, fontweight="bold", color="#15344a")
    return fig


if __name__ == "__main__":
    verify()
    folder = OUT / "figures"
    folder.mkdir(exist_ok=True,parents=True)
    for i in range(1,22):
        fig = draw(i)
        fig.savefig(folder/f"F{i}.png",dpi=150)
        fig.savefig(folder/f"F{i}.svg",metadata={"Date":None})
        svg = folder/f"F{i}.svg"
        svg.write_bytes(('\n'.join(x.rstrip() for x in svg.read_text('utf8').splitlines())+'\n').encode())
        plt.close(fig)
    print("Redrew F1–F21 in outputs/figures (PNG and SVG).")
