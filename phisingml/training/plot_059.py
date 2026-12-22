"""Render only label- and cell-level Kaggle aggregates."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

LABELS = {
    "no_anchor":"Không có thẻ liên kết",
    "no_usable_target":"Có thẻ nhưng thiếu đích hợp lệ",
    "internal_only":"Chỉ liên kết nội miền",
    "has_external":"Có liên kết ngoài miền",
    "sensitive_form":"Form có ô nhạy cảm",
    "password_form":"Form có ô mật khẩu",
    "otp_form":"Form có ô OTP",
    "card_form":"Form có ô thông tin thẻ",
    "password_otp_same_form":"Mật khẩu và OTP cùng form",
    "sensitive_orphan":"Ô nhạy cảm không gắn form",
    "sensitive_action_absent":"Form nhạy cảm thiếu action",
    "sensitive_action_empty":"Form nhạy cảm có action rỗng",
    "sensitive_action_external":"Form nhạy cảm gửi khác miền",
    "sensitive_action_downgrade":"Form nhạy cảm từ HTTPS về HTTP",
    "sensitive_override_external":"Nút gửi đổi đích ra ngoài miền",
}


def plot(folder):
    df = pd.read_csv(folder/"features.csv").set_index(["cell","label","feature"])
    cov = pd.read_csv(folder/"coverage.csv").set_index(["cell","label"])
    cols = [(cell,label) for cell in (1,0,3,2) for label in (0,1)]
    z = np.array([[df.loc[(c,l,key),"active_rate"] for c,l in cols] for key in LABELS])
    fig,ax = plt.subplots(figsize=(13.6,8.8))
    fig.subplots_adjust(left=.32,right=.98,top=.77,bottom=.11)
    cmap = LinearSegmentedColormap.from_list("teal",["#f0f6f6","#b0e2d4","#328d86","#12455a"])
    ax.imshow(z,cmap=cmap,vmin=0,vmax=1,aspect="auto")
    for i,j in np.ndindex(z.shape):
        s = "—" if np.isnan(z[i,j]) else f"{z[i,j]*100:.1f}%".replace(".",",")
        ax.text(j,i,s,ha="center",va="center",fontsize=10,
                color="white" if z[i,j]>.58 else "#0e3643")
    for i in range(0,8,2):
        c = cols[i][0]
        name = ("HTTPS" if c>=2 else "HTTP")+(" gốc" if c%2 else " ngoài gốc")
        ax.text(i+.5,-1.85,name,ha="center",va="center",fontweight="bold",color="#163848",fontsize=12)
    for j,(c,l) in enumerate(cols):
        title = ("Phishing" if l else "Hợp pháp")+f"\nn = {cov.loc[(c,l),'eligible']:,}".replace(",",".")
        ax.text(j,-1,title,ha="center",va="center",fontsize=9.5,color="#364d59")
    ax.set_yticks(range(len(LABELS)),LABELS.values(),fontsize=11,color="#173643")
    ax.set_xticks([])
    ax.tick_params(length=0,pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for j in (1.5,3.5,5.5):
        ax.axvline(j,color="white",lw=4)
    for i in (3.5,9.5):
        ax.axhline(i,color="white",lw=4)
    fig.text(.033,.936,"Tín hiệu DOM theo giao thức và đường dẫn",fontsize=22,weight="bold",color="#10384a")
    fig.text(.034,.891,"Tỷ lệ trang có dấu hiệu trong từng cột  •  Chỉ tính các hàng train đủ HTML  •  Màu đậm hơn biểu thị tỷ lệ cao hơn",fontsize=11,color="#365464")
    fig.text(.034,.053,"059   /   PhreshPhish pilot train     •     Đích gửi là khai báo tĩnh trong HTML. Các ô 0,0% có thể do làm tròn.",fontsize=10,color="#365464")
    fig.savefig(folder/"dom-coverage.png",dpi=145,facecolor="white")
    plt.close(fig)


if __name__=="__main__":
    plot(Path("reports/kaggle-059"))
