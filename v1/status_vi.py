"""Localize the pinned V1 frontend while preserving wire values and machine-readable IDs."""

from __future__ import annotations


def apply(files: dict[str, bytes]) -> None:
    def patch(
        name: str,
        imports: str,
        *changes: tuple[str, str] | tuple[str, str, int],
        blocks: tuple[tuple[str, str, str], ...] = (),
    ) -> None:
        path = "frontend/" + (
            name
            if name.endswith((".mjs", ".tsx", ".json"))
            else f"src/features/{name}.tsx"
        )
        source = files[path].decode().replace("\r\n", "\n")
        for start, stop, replacement in blocks:
            if source.count(start) != 1:
                raise ValueError(f"{name}: expected one {start}")
            i = source.index(start)
            j = source.index(stop, i + len(start))
            source = source[:i] + replacement + source[j:]
        for change in changes:
            old, new, *count = change
            if source.count(old) != (count or [1])[0]:
                raise ValueError(f"{name}: unexpected number of occurrences of {old!r}")
            source = source.replace(old, new)
        if imports:
            prefix = ".." if name.startswith("src/app/") else "../.."
            source = (
                "import { "
                + imports
                + " } from '"
                + prefix
                + "/services/statusVi'\n"
                + source
            )
        files[path] = source.encode()

    patch(
        "package.json",
        "",
        ('tests/admin.test.mjs"', 'tests/admin.test.mjs tests/status-vi.test.mjs"'),
    )
    patch(
        "src/app/App.tsx",
        "vi",
        blocks=(
            (
                "const availability = {",
                "function ServiceStatus",
                "const availability = vi.availability\n\n",
            ),
        ),
    )
    patch(
        "admin/shared",
        "label as vn, vi, type ViGroup",
        (
            "data.stale ? 'warn' : 'ok'",
            "data.stale ? 'warn' : data.partial ? 'info' : 'ok'",
        ),
        ("'STALE · Chậm dữ liệu'", "vi.freshness.STALE"),
        (">PARTIAL · Thiếu dữ liệu</Badge>", ">{vi.freshness.PARTIAL}</Badge>"),
        (">Ít mẫu</Badge>", ">{vi.freshness.LOW_VOLUME}</Badge>"),
        ("items, names = {}, empty", "items, group, empty"),
        ("names?: Record<string, string>", "group?: ViGroup"),
        (
            "<span>{names[r.code] || r.code}</span>",
            "<span title={group ? r.code : undefined}>{group ? vn(group, r.code) : r.code}</span>",
        ),
        ("{purposes[p]}", "{vn('purpose', p)}"),
        ("{reasons[r as keyof typeof reasons] ?? r}", "{vn('change', r)}"),
        blocks=(
            ("const purposes = {", "\n", ""),
            (
                "export const reasons = {",
                "type Command",
                "export const reasons = vi.change\n\n",
            ),
        ),
    )
    patch(
        "admin/Incidents",
        "label as vn, vi, auditAction, auditReason, auditVersion",
        ("resource: item.rule +", "resource: vn('rule', item.rule) +"),
        ("before: states[item.state]", "before: vn('incident', item.state)"),
        (
            "<option>P0</option><option>P1</option><option>P2</option>",
            "{Object.entries(vi.severity).map(([code, text]) => <option key={code} value={code}>{text}</option>)}",
        ),
        (">{item.severity}</Badge>", ">{vn('severity', item.severity)}</Badge>"),
        (
            "<strong>{rules[item.rule] ?? item.rule}</strong>",
            "<strong title={item.rule}>{vn('rule', item.rule)}</strong>",
        ),
        ("{states[item.state]}", "{vn('incident', item.state)}"),
        (
            "{item.rule} · {item.version} · {item.owner_role}",
            "{item.version} · {vn('role', item.owner_role)}",
        ),
        (
            "{states[step.state]}</strong> · {step.reason}",
            "{vn('incident', step.state)}</strong> · {auditReason(step.reason)}",
        ),
        ("'Khôi phục ') + component", "'Khôi phục ') + label.toLocaleLowerCase('vi')"),
        (
            "<td>{rules[r.rule] ?? r.rule}<small>{r.rule}</small></td>",
            "<td title={r.rule}>{vn('rule', r.rule)}</td>",
        ),
        (
            "value.stale || r.status === 'INSUFFICIENT'",
            "value.stale || r.status !== 'NORMAL'",
        ),
        (
            "r.status === 'FIRING' ? 'Cảnh báo' : r.status === 'INSUFFICIENT' ? 'Thiếu mẫu' : value.stale ? 'Đã cũ' : 'Trong ngưỡng'",
            "value.stale && r.status === 'NORMAL' ? vi.freshness.STALE : vn('signal', r.status)",
        ),
        (
            "<option key={t}>{t}</option>",
            "<option key={t} value={t}>{vn('audit', t)}</option>",
        ),
        (
            "<strong>{r.action}</strong>",
            "<strong title={r.action}>{auditAction(r.action)}</strong>",
        ),
        ("{r.result ?? 'Chưa rõ'}", "{vn('audit', r.result, 'Chưa rõ')}"),
        (
            "{r.actor_role ?? 'Hệ thống'} · {r.access_purpose ?? '—'} · {r.reason}",
            "{vn('role', r.actor_role, 'Hệ thống')} · {vn('purpose', r.access_purpose)} · <span title={r.reason}>{auditReason(r.reason)}</span>",
        ),
        ("{r.component} ·", "{r.component && vn('component', r.component) + ' · '}"),
        (
            '<input name="action" maxLength={64} placeholder="TRACE_READ"/></label>',
            (
                '<input name="action" list="audit-actions" maxLength={64} placeholder="Tìm mã thao tác"/></label>\n          '
                '<datalist id="audit-actions">{Object.entries(vi.action).map(([code, text]) => <option key={code} value={code}>{text}</option>)}</datalist>'
            ),
        ),
        (
            "Object.values(filters).join(' / ')",
            "Object.entries(filters).map(([k, v]) => k === 'result' ? vn('audit', v) : k === 'action' ? auditAction(v) : v).join(' / ')",
        ),
        (
            "{r.before_version || '—'} → {r.after_version || '—'}",
            "{auditVersion(r.action, r.before_version)} → {auditVersion(r.action, r.after_version)}",
        ),
        (
            "{enabled ? 'Cho phép' : 'Đã cô lập'}",
            "{enabled ? vi.control.enabled : vi.control.disabled}",
        ),
        (
            "before={enabled ? 'Cho phép' : 'Cô lập'} after={enabled ? 'Cô lập' : 'Cho phép'}",
            "before={enabled ? vi.control.enabled : vi.control.disabled} after={enabled ? vi.control.disabled : vi.control.enabled}",
        ),
        ('title="Cô lập chức năng"', 'title="Bật hoặc tạm ngừng chức năng"'),
        ("hoặc cô lập chức năng", "hoặc tạm ngừng chức năng"),
        ("sau khi cô lập", "sau khi tạm ngừng chức năng"),
        ("Cần phiếu sự cố đúng vai", "Cần phiếu sự cố phù hợp với quyền của bạn"),
        ("Ghi nhận khắc phục", "Ghi nhận đã giảm ảnh hưởng"),
        ("(enabled ? 'Cô lập '", "(enabled ? 'Tạm ngừng '"),
        blocks=(
            (
                "const states = {",
                "type IncidentTicket",
                "const states = vi.incident\n\n",
            ),
        ),
    )
    patch(
        "admin/TraceView",
        "label as vn, vi, traceReason",
        ("{stateNames[entry.status]}", "{vn('trace', entry.status)}"),
        (">Trước P1</Badge>", ">Trước khi có điểm ban đầu</Badge>", 2),
        (
            "{entry.operation}",
            "<span title={entry.operation}>{vn('operation', entry.operation)}</span>",
            2,
        ),
        (
            "PARTIAL · Thiếu mốc hoặc nhánh xử lý. Chưa thể kết luận hết thời gian.",
            "Nhật ký chưa đầy đủ. Chưa thể xác định tổng thời gian xử lý.",
        ),
        (
            "{entry.mode ?? '—'} / {entry.route ?? '—'}",
            "{vn('mode', entry.mode)} / {vn('route', entry.route)}",
        ),
        ("{entry.claim ?? '—'}", "{vn('claim', entry.claim)}"),
        (
            "{entry.lookup ?? '—'} / {entry.fallback ?? '—'}",
            "{vn('lookup', entry.lookup)} / {vn('fallback', entry.fallback)}",
        ),
        ("{trace.decision.mode ?? '—'}", "{vn('advice', trace.decision.mode)}"),
        (
            "{trace.llm_calls?.[0]?.status ?? '—'}",
            "{vn('call', trace.llm_calls?.[0]?.status)}",
        ),
        ("{trace.dispatch.evidence}", "{vn('delivery', trace.dispatch.evidence)}"),
        ("{stageNames[e.stage] ?? e.stage}", "{vn('stage', e.stage)}"),
        (
            "<code>{e.stage}</code> · {e.status}",
            "<span title={e.stage}>{vn('event', e.status)}</span>",
        ),
        ("Mô hình / prompt", "Mô hình / chỉ dẫn"),
        ("<small>Span <code>", "<small>Mã bước <code>"),
        (" · Cha <code>", " · Bước cha <code>"),
        (
            "<summary>Liên kết và phiên bản</summary>",
            "<summary>Liên kết và phiên bản</summary><small>Mã kỹ thuật · {[entry.operation, entry.status, entry.stage, entry.reason_code, entry.mode, entry.route, entry.lookup, entry.fallback].filter(Boolean).join(' · ')}</small>",
        ),
        (
            "<code>{e.reason}</code>",
            "<span title={e.reason}>{traceReason(e.stage, e.reason)}</span>",
        ),
        (
            "{stageNames[entry.stage] ?? entry.stage} · {entry.reason_code} · {entry.mode ?? 'Chưa ghim tuyến'}",
            "{vn('stage', entry.stage)} · <span title={entry.reason_code}>{traceReason(entry.stage, entry.reason_code)}</span> · {vn('mode', entry.mode, 'Chưa chọn kiểu phân tích')}",
        ),
        (
            "<option key={v}>{v}</option>",
            "<option key={v} value={v}>{vn(key, v)}</option>",
        ),
        (
            'name="reason" placeholder="NOT_READY"',
            'name="reason" placeholder="Nhập mã lý do"',
        ),
        blocks=(
            (
                "const stageNames:",
                "function EntryState",
                "const stageNames = vi.stage\nconst stateNames = vi.trace\n",
            ),
        ),
    )

    patch(
        "admin/Dashboard",
        "label as vn, vi",
        (
            "<option>B1</option><option>B3</option><option>B4</option>",
            "{Object.entries(vi.mode).map(([code, text]) => <option key={code} value={code}>{text}</option>)}",
            2,
        ),
        (
            "{r.mode} · {r.mode === 'B1' ? 'URL' : r.mode === 'B3' ? 'URL + HTML' : 'Shadow'}",
            "{vn('mode', r.mode)}",
        ),
        (
            "Từ tiếp nhận đến ghi nhận P1. Mỗi tuyến có ngưỡng p95 riêng.",
            "Từ lúc nhận yêu cầu đến khi lưu điểm ban đầu (P1). 95% lượt xử lý mất không quá thời gian ghi ở cột p95.",
        ),
        ("Chỉ hiện lượt có bản ghim {mode}.", "Đang lọc theo {vn('mode', mode)}."),
        (
            "yêu cầu đầy đủ bị hạ cấp",
            "yêu cầu phân tích đầy đủ chỉ xử lý được một phần",
        ),
        ("Hạ cấp trên yêu cầu đầy đủ", "Tỉ lệ yêu cầu chỉ xử lý được một phần"),
        (
            "{data.item_degraded} hạ cấp",
            "{data.item_degraded} mục chỉ xử lý được một phần",
        ),
        (
            "<code>{row.operation}</code>",
            "<span title={row.operation}>{vn('operation', row.operation)}</span>",
        ),
        (
            "Mời xác minh tính theo P1 có tuyến VERIFY và bật lời mời.",
            "Chỉ tính các đánh giá có bật lời mời xác minh và được chọn để xác minh.",
        ),
        (
            "Object.values(cut).join(' / ')",
            "Object.entries(cut).map(([key, value]) => key === 'mode' ? vn('mode', value) : value).join(' / ')",
        ),
        ("lượt không cam kết gửi", "lượt chưa ghi nhận lệnh gửi"),
        ("lượt sau khi cam kết gửi", "lượt sau khi ghi nhận lệnh gửi"),
        ("Chốt quyền gửi", "Lệnh gửi đã ghi nhận"),
        ("Chưa chốt gửi", "Chưa ghi nhận lệnh gửi"),
        ("Phiên bản prompt", "Phiên bản chỉ dẫn"),
        ("Mô hình và prompt", "Mô hình và chỉ dẫn"),
        ("Mã nguyên nhân", "Nguyên nhân"),
        ("Agent &amp; RAG", "{vi.menu.rag}"),
        (">LLMOps</button>", ">{vi.menu.llm}</button>"),
        (
            "<Bars items={data.stages} empty=",
            '<Bars items={data.stages} group="stage" empty=',
        ),
        *[
            (
                f"<Bars items={{data.{field}}}/>",
                f'<Bars items={{data.{field}}} group="{group}"/>',
            )
            for field, group in (
                ("reasons", "reason"),
                ("evidence", "evidence"),
                ("citations", "citation"),
                ("fallbacks", "fallback"),
            )
        ],
        *[
            (
                f"<Bars items={{data.{field}}} names={{labels}}/>",
                f'<Bars items={{data.{field}}} group="{group}"/>',
            )
            for field, group in (
                ("routes", "route"),
                ("lookup", "lookup"),
                ("advice", "advice"),
                ("delivery", "delivery"),
            )
        ],
        blocks=(("const labels = {", "function Chart", ""),),
    )
    patch(
        "admin/Accounts",
        "label as vn, vi",
        (
            "const decisions = { PENDING: 'Chờ thẩm định', REVIEWED: 'Đã xem xét', REJECTED: 'Đã từ chối' }",
            "const decisions = vi.feedback",
        ),
        (
            "const current = enabled ? 'Hoạt động' : 'Đã vô hiệu'",
            "const current = vn('account', row.state)",
        ),
        (
            "after={enabled ? 'Đã vô hiệu' : 'Hoạt động'}",
            "after={enabled ? vi.account.DISABLED : vi.account.ACTIVE}",
        ),
        ("row.roles.join(', ')", "row.roles.map(r => vn('role', r)).join(', ')"),
        (
            "row.proposal.join(', ')",
            "row.proposal.map(r => vn('role', r)).join(', ')",
            2,
        ),
        ("newRoles.join(', ')", "newRoles.map(r => vn('role', r)).join(', ')"),
        ("/>{role}", "/>{vn('role', role)}"),
        ("Quyền RELEASER", "Quyền phát hành"),
        ("+ row.target +", "+ vn('target', row.target) +"),
        (">{row.target}</Badge>", ">{vn('target', row.target)}</Badge>"),
    )
    patch(
        "admin/AdminPage",
        "label as vn, vi",
        ("'agentops', 'AgentOps'", "'agentops', vi.menu.agent"),
        ("<code key={r}>{r}</code>", "<code key={r} title={r}>{vn('role', r)}</code>"),
        ("{access.env}</Badge>", "{vn('environment', access.env)}</Badge>"),
    )
    patch(
        "admin/Reports",
        "label as vn, vi",
        ("<Badge>AUDITOR</Badge>", "<Badge>{vi.role.AUDITOR}</Badge>"),
        ("<Badge>{r.mode}</Badge>", "<Badge>{vn('mode', r.mode)}</Badge>"),
    )
    patch(
        "admin/KnowledgeReview",
        "label as vn, vi, releaseState",
        ("{labels[row.reason]}", "{vn('lookup', row.reason)}"),
        (
            "  const labels = { MISS: 'Chưa có mục khớp', HINT: 'Chỉ có gợi ý', REVOKED: 'Đã thu hồi', ERROR: 'Lỗi tra cứu' }",
            "",
        ),
        ("{row.state}</Badge>", "{vn('source', row.state)}</Badge>"),
        (
            "before={row.state} after={state}",
            "before={vn('source', row.state)} after={vn('source', state)}",
        ),
        (
            "before={row.state} after={decision}",
            "before={releaseState(row.state)} after={vn('release', decision)}",
        ),
        (
            'before={row.state} after="REVOKED"',
            "before={releaseState(row.state)} after={vi.release.REVOKED}",
        ),
        ("{row.decision ?? row.state}", "{releaseState(row.state, row.decision)}"),
        ("<Badge>{row.mode}</Badge>", "<Badge>{vn('mode', row.mode)}</Badge>"),
        (
            "+ row.active_revision : row.state",
            "+ row.active_revision : vn('model', row.state)",
        ),
        ("resource={'Tuyến ' + row.mode}", "resource={vn('mode', row.mode)}"),
        (
            "<small>Đang dùng <code>{value.current_version}</code></small>",
            "<small>{value.current_version === 'NONE@0' ? 'Chưa có phiên bản đang dùng' : <>Đang dùng <code>{value.current_version}</code></>}</small>",
        ),
        (
            "before={current} after={target} choices={['REVIEWED','CORRECTION']}",
            "before={current === 'NONE@0' ? 'Chưa có phiên bản đang dùng' : current} after={target} choices={['REVIEWED','CORRECTION']}",
        ),
    )
    patch(
        "admin/Editorial",
        "label as vn, vi",
        ("{row.state}</Badge>", "{vn('card', row.state)}</Badge>"),
        (
            "before={row.state} after={verbs[action][1]}",
            "before={vn('card', row.state)} after={vn('card', verbs[action][1])}",
        ),
        ("{job.state}</Badge>", "{vn('job', job.state)}</Badge>"),
        ("{job.last_outcome || '—'}", "{vn('outcome', job.last_outcome)}"),
        (
            "{job.error_code && ' · ' + job.error_code}",
            "{job.error_code && job.error_code !== job.last_outcome && ' · ' + vn('outcome', job.error_code)}",
        ),
        ("before={job.state}", "before={vn('job', job.state)}"),
        ('after="STOPPED"', "after={vi.job.STOPPED}"),
    )
    patch(
        "assessment/AssessmentReport",
        "label as vn, vi, traceReason",
        ("<small>Điểm P1</small>", "<small>Điểm rủi ro</small>"),
        ("Điểm P1 gốc", "Điểm đánh giá ban đầu (P1)"),
        ("{steps[s.stage] ?? 'Bước xử lý'}", "{vn('stage', s.stage)}"),
        ("Phân tích hạn chế.", "Chỉ phân tích được một phần."),
        ("Dự đoán của mô hình {a.mode}", "Cách đánh giá · {vn('mode', a.mode)}"),
        ("{states[label.state]}", "{vn('prediction', label.state)}"),
        (
            "Mã trạng thái đầu vào</dt><dd><code>{a.coverage.reason}</code>",
            "Tình trạng đầu vào</dt><dd>{vn('coverage', a.coverage.reason)} <code>{a.coverage.reason}</code>",
        ),
        ("{a.route} · Tối đa", "{vn('route', a.route)} · Tối đa"),
        (
            "<code>{s.stage}</code><span>{s.status} · {s.reason}</span>",
            "<span>{vn('event', s.status)}</span><span>{s.reason !== 'OK' && traceReason(s.stage, s.reason)}</span>",
        ),
        (
            "Đã ghi <code>TRACE_READ · {audit}</code>",
            "Đã ghi nhật ký · {vi.action.TRACE_READ} · {vn('audit', audit)}",
        ),
        blocks=(
            (
                "const reasons:",
                "const rules:",
                "const reasons: Record<string, string> = vi.coverage\n",
            ),
            ("const steps:", "export function CopyId", ""),
            ("const states = {", "\n", ""),
        ),
    )
    patch(
        "verification/VerificationPage",
        "fallbackNotice",
        (
            ": s.fallback_reason === 'TIMEOUT' ? 'Đã hết thời gian chờ diễn giải.'\n    : 'Chưa có hướng dẫn riêng phù hợp.'",
            ": fallbackNotice(s.fallback_reason)",
        ),
    )

    patch(
        "tests/admin.browser.mjs",
        "",
        (
            "getByText('NOT_READY', { exact: true })",
            "locator('.ops-trace').getByText('Hệ thống chưa sẵn sàng', { exact: true }).first()",
            2,
        ),
        ("link(page, 'AgentOps')", "link(page, 'Hoạt động trợ lý')"),
        ("button(page, 'LLMOps')", "button(page, 'Hoạt động của mô hình')"),
        ("hasText: 'Đang điều tra'", "hasText: 'Đã tiếp nhận, đang xử lý'"),
        ("getByText('STOPPED',", "getByText('Đã dừng lịch',"),
        ("getByText('REVOKED',", "getByText('Đã thu hồi mẫu',"),
        ("getByText('APPROVED',", "getByText('Đã duyệt, chờ phát hành',"),
        (
            "mobile.getByText('TRACE_READ',",
            "mobile.locator('.ops-rows').getByText('Xem nhật ký xử lý',",
        ),
        (
            "    await page.getByLabel('Lỗi trước P1').uncheck()",
            """    for (const [field, code, text] of [
      ['mode','B1','B1 · Chỉ xét địa chỉ'], ['lookup','REVOKED','Nguồn đã bị thu hồi'],
      ['route','EXPLAIN_ONLY','Chỉ giải thích kết quả'], ['status','DEGRADED','Chỉ xử lý được một phần'],
    ]) {
      const option = page.locator(`select[name="${field}"] option[value="${code}"]`)
      assert.equal(await option.textContent(), text)
    }
    await page.getByLabel('Lỗi trước P1').uncheck()""",
        ),
        (
            "    await mobile.getByLabel('Thao tác', { exact: true }).fill('TRACE_READ')",
            """    assert.equal(await mobile.locator('select[name=result] option[value=DENY]').textContent(), 'Từ chối truy cập')
    await mobile.getByLabel('Thao tác', { exact: true }).fill('TRACE_READ')""",
        ),
        (
            "    await capture(p, 'm11-' + label)",
            """    assert(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), label)
    await capture(p, 'm11-' + label)""",
        ),
        (
            "    await modal.getByLabel('Lý do').selectOption('SECURITY_REVIEW')",
            """    await modal.getByText('Đang hoạt động', { exact: true }).waitFor()
    await modal.getByText('Đã vô hiệu hóa', { exact: true }).waitFor()
    await modal.getByLabel('Lý do').selectOption('SECURITY_REVIEW')""",
        ),
    )
    patch(
        "tests/browser.mjs",
        "",
        (
            "getByText('Phân tích hạn chế.')",
            "getByText('Chỉ phân tích được một phần.')",
        ),
        (
            "        assert((await body(page)).includes(data.coverage.reason))",
            """        assert((await body(page)).includes(data.coverage.reason))
        const input = page.getByText('Tình trạng đầu vào', { exact: true }).locator('..')
        assert.equal(await input.locator('code').textContent(), data.coverage.reason)
        assert.match(await input.innerText(), /Bạn chỉ gửi địa chỉ|Mô hình sử dụng địa chỉ/)""",
        ),
        ("TRACE_READ · OK", "Xem nhật ký xử lý · Thành công"),
        ("TRACE_READ · MISSING", "Xem nhật ký xử lý · Không tìm thấy dữ liệu"),
        (
            "assert(text.includes('Chưa đủ căn cứ'))",
            "assert(text.includes('Chưa đủ thông tin để đánh giá'))",
        ),
        (
            "assert(!(await body(b)).includes('bundle_selected'))",
            "assert(!(await body(b)).includes('bundle_selected'))\n  assert(!(await body(b)).includes('Chọn mô hình'))",
        ),
    )
