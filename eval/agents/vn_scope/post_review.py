"""Post-evaluation development branch. Excluded from the sealed REVIEW comparison."""
from pathlib import Path
import re
import runpy
import unicodedata

base = runpy.run_path(str(Path(__file__).with_name("scope.py")))
# Only an explicit transition, e.g. "bây giờ", can replace an incompatible claim.
base["policy"]["forward"] = [item for item in base["policy"]["forward"]
                             if item[0] not in {"IN_APP", "FEE_DEDUCT", "BUY_MORE"}]
ALIAS = {
    "máy công cộng": "máy dùng chung",
    "phải làm chi": "phải làm gì",
    "xu ly sao": "xu ly the nao",
    "e dung ten": "em dung ten",
    "e đứng tên": "em đứng tên",
    "rút lời từ khoản": "rút tiền lời từ khoản",
    "chụp ảnh": "chụp hình",
    "vay mua": "vay tiền mua",
    "chuyển riêng khoản phí": "chuyển phí riêng",
    "tui lộn": "tôi đính chính",
    "tôi nhầm rồi": "tôi đính chính",
    "nghe lại chỉ": "đính chính chỉ",
    "giao dịch cũ": "lệnh khác",
}


class Revised(base["Scope"]):
    def prompt(self):
        if self.reason == "reward_demands":
            return "Họ yêu cầu trả phí, mua thêm hàng hay cả hai? Tạm dừng làm theo yêu cầu."
        return super().prompt()

    def select_demands(self, selected, withdrawing=False):
        """Resolve the pending question about purchase and fee requests. Do not treat a request as a payment."""
        event = self.events[self.active]
        old = self.values[1]
        order = sorted(selected, key=lambda code: code != old)
        event["history"] = [pair for pair in event["history"] if pair[0] not in (1, 2)]
        for slot in (1, 2):
            self.values.pop(slot, None)
            event["time"].pop(slot, None)
        for slot, code in enumerate(order, 1):
            self.values[slot] = code
            event["time"][slot] = "now"
            event["history"] = (event["history"] + [(slot, code)])[-16:]
        self.last = event["last"] = None if withdrawing else len(order)
        self.suspended, self.pending_topic = False, None
        self.reason = "retract" if withdrawing else "updated"
        self.revision += 1
        return self.reply("RETRACT" if withdrawing else "ANSWER")

    def step(self, text):
        s = unicodedata.normalize("NFC", text.casefold()).strip()
        if len(s) > 500 or re.search(r"\d|https?://|@|<|>", s) or base["blocked"].search(base["words"](s)):
            return super().step(text)
        if base["blocked"].search(base["fold"](s)):
            return super().step(text)
        if self.topic == "REWARD" and (self.reason == "reward_demands" or (2 in self.values and not self.suspended)):
            # Use a closed vocabulary here. In particular, quoted text, negation and
            # questions cannot select an answer simply by containing these words.
            choice = s.rstrip(".!")
            if self.reason == "reward_demands" and choice in {"cả hai", "ca hai", "cả hai yêu cầu", "cả hai ạ"}:
                return self.select_demands({"PAY_FEE", "BUY_MORE"})
            if choice in {"chỉ trả phí", "chi tra phi", "chỉ mua thêm", "chi mua them"}:
                code = "PAY_FEE" if "phi" in base["words"](choice) else "BUY_MORE"
                return self.select_demands({code})
            if 2 in self.values:
                if choice in {"rút ý trả phí", "bỏ ý trả phí", "rút ý mua thêm", "bỏ ý mua thêm"}:
                    keep = "BUY_MORE" if "phí" in choice else "PAY_FEE"
                    return self.select_demands({keep}, withdrawing=True)
                incoming = base["assignments"](self.kb["groups"]["REWARD"], base["fold"](s))
                if incoming is None or 1 in incoming:
                    return self.stop("reward_demands", self.topic)
        for term, value in ALIAS.items():
            s = re.sub(r"\b" + re.escape(term) + r"\b", value, s)
        s = re.sub(r"\brut lai tu (?=co phieu|trai phieu|quy dau tu)", "rút tiền lời từ ", s)
        s = re.sub(r"\bchả có chơi (?:trò )?dự thưởng\b", "dự thưởng không tham gia", s)
        s = re.sub(r"^tiền vay\b", "khoản vay", s)
        if self.topic == "LOAN" or "khoản vay" in s:
            s = re.sub(r"\bđã về tài khoản\b", "đã vào tài khoản", s)
        if self.topic == "INVEST":
            # A stated fee policy is not a claim that any funds have arrived.
            s = re.sub(r"\bphí sẽ trừ trực tiếp\b", "phí trừ trực tiếp", s)
            s = re.sub(r"\bhọ lại (?:kêu|đòi|bắt)\b", "giờ họ đòi", s)
            # A new direct demand is evidence of solicitation, not a payment by the user.
            s = re.sub(r"\b(môi giới gọi|họ|ho) (bắt nộp thêm|bat minh nop rieng|bắt mình nộp riêng)\b(?!.*\b(?:không|khong|chưa|chua)\b)",
                       r"\1 vừa \2", s)
        if self.topic == "REWARD":
            s = re.sub(r"\bchi e ke ben\b", "người khác kể", s)
            s = re.sub(r"\b(ho doi tien ship|họ đòi tiền ship) (?:r|rồi)$", r"giờ \1", s)
        if self.topic == "RECOVERY":
            s = re.sub(r"\bđã được (?:tôi|tui|em) cho điều khiển\b", "tôi đã cho điều khiển", s)
            s = re.sub(r"^nhớ kỹ (?=(?:tôi|tui) chưa)", "xác nhận lại ", s)
        # Foreign documents and unrelated software are not objects in this case.
        if self.topic in {"RECOVERY", "LOAN"}:
            s = re.sub(r"\b(?:là cho phần mềm riêng của|trên hợp đồng bảo hiểm khác)\b",
                       "là chuyện của người khác ", s)
        # A shop mentioned as a contact does not supersede the parcel in focus.
        if self.topic == "SHOP":
            s = re.sub(r"\b(?:ho moi gui|họ mới gửi)\b", "vừa gửi", s)
            # The background "at first" does not timestamp a contradictory new claim.
            n = base["fold"](s)
            if (self.values.get(1) == "IN_APP" and re.fullmatch(
                    r"(?:toi |em )?(?:lam|tra|hoan) (?:qua |tren )?(?:trang rieng|link rieng|ngoai san)", n)):
                return self.stop("conflict", self.topic)
        if self.topic == "DELIVERY":
            s = re.sub(r"\b(?:voi|với|của|cua) shop\b", "với bên bán", s)
            s = re.sub(r"\b(kiện|kien|gói|goi) ([abc])\b",
                       lambda m: "kiện " + {"a": "thứ nhất", "b": "thứ hai", "c": "thứ ba"}[m[2]], s)
            if not base["denial"].search(base["fold"](s)):
                s = re.sub(r"\bmã (?:\w+ ){1,3}nhà (?:tui|tôi|mình) không khớp\b", "mã không khớp", s)
        if self.topic == "EDU":
            s = re.sub(r"\bho so ([abc])\b", r"hồ sơ \1", s)
        if self.topic == "LOAN":
            # The speaker can call it "my file" while the actual borrower is a relative.
            s = re.sub(r"\bhồ sơ của (?:tui|tôi|mình) (?=(?:má|mẹ|bố|ba|tía) (?:tui |tôi )?đứng tên)",
                       "riêng hồ sơ này ", s)
        result = super().step(s)
        if (self.topic == "REWARD" and self.pending_topic == "REWARD" and self.reason == "conflict"
                and self.values.get(1) in {"PAY_FEE", "BUY_MORE"}):
            group = self.kb["groups"]["REWARD"]
            n = base["fold"](s)
            delta = base["assignments"](group, n)
            if (delta and {delta.get(1), self.values[1]} == {"PAY_FEE", "BUY_MORE"}
                    and not base["named"](n, group)):
                return self.stop("reward_demands", self.topic)
        return result
