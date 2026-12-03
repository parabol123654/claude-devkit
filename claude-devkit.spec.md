# claude-devkit: Spec sửa lỗi (bản chốt)

- **Repo:** `/home/manh/claude-devkit`, commit gốc `fea8264` (v1.2.0).
- **Nguồn:** spec này tự đủ; các tài liệu review gốc không nằm trong repo và không cần để thực thi.
- **Cách đã kiểm chứng:**
  - Chạy lại từng hook bằng bash 5.2.
  - Chạy `claude plugin validate .` (kết quả: pass, kèm 2 cảnh báo: CLAUDE.md ở gốc plugin không được nạp, và thiếu icon).
  - Đối chiếu tài liệu Claude Code tại `code.claude.com/docs/en/hooks`, `…/plugins/manifest-reference`, `…/skills`.

## 0. Luật thực thi (bắt buộc)

1. Đọc `CONTRIBUTING.md` và `CLAUDE.md`.
2. **Mỗi task một branch** `fix/<id>-<slug>`. Commit message theo định dạng `<type>: <summary>` (`CONTRIBUTING.md:63`). Không dùng `--no-verify`, không push.
3. Mọi thay đổi người dùng có thể nhận thấy đều phải thêm một dòng vào `## [Unreleased]` trong `CHANGELOG.md` (`CONTRIBUTING.md:64`). Không tự bump version; việc đó để maintainer làm khi release.
4. **Hook phải là bash thuần**, chạy được khi `PATH=""`: không gọi `jq`, `python`, `cat`, `sed` hay bất kỳ lệnh ngoài nào. Hook phải exit 0 với mọi input bất thường, trừ khi chặn lệnh chính là việc của nó (`CONTRIBUTING.md:44`). Mỗi hook sửa đổi phải có test trong `check_hooks()` của `scripts/validate.py`.
5. Nếu sửa `CLAUDE.md` thì phải chạy `cp CLAUDE.md AGENTS.md`.
6. **Verify:**

   ```bash
   python3 scripts/validate.py
   claude plugin validate .
   ```

## 1. Thứ tự và phụ thuộc

| # | Task | Ưu tiên | Phụ thuộc |
|---:|---|---|---|
| 1 | D2: đường dẫn `references/` không tìm thấy khi cài plugin | P1 | — |
| 2 | D1: context của SessionStart vượt trần 10.000 ký tự, vòng lặp O(n²) | P1 | — |
| 3 | D3: cứng hoá 3 hook | P2 | sau D1 (cùng sửa `session-start.sh`) |
| 4 | D4: `validate.py`, regex quét secret, cơ chế override agent | P2 | sau D2 (cách kiểm tra `references` phải hiểu `${CLAUDE_PLUGIN_ROOT}`) |
| 5 | D5: 11 cặp command và skill trùng tên | P2 | sau D4 (cùng sửa `check_references()`) |

---

## D2 [P1]: Đường dẫn `references/` không tìm thấy khi cài plugin

**Vấn đề:**
- Bốn file dùng đường dẫn tương đối tới `references/`:
  - `skills/security/SKILL.md:42`
  - `skills/ship/SKILL.md:25`
  - `skills/principles/SKILL.md:55`
  - `agents/security-auditor.md:6`
- Khi plugin được cài vào một repo khác, Claude đọc các đường dẫn này theo thư mục làm việc của repo đó, nên không tìm thấy file. Tài liệu Claude Code không mô tả cách nào để đường dẫn tương đối resolve về gốc plugin.

**Sửa:**
1. Đổi cả 4 chỗ thành `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`. Tài liệu manifest xác nhận biến này được thay vào *"Anywhere in the Markdown body"* của skill, command và agent.
2. Sửa mục cài thủ công trong README (`README.md:~40`): thêm bước copy `references/`, và ghi chú rằng khi không dùng hệ thống plugin thì phải thay `${CLAUDE_PLUGIN_ROOT}/references/` bằng đường dẫn đã copy tới.

**Done khi:** `grep -rn 'references/' skills agents commands` chỉ còn ra các đường dẫn có tiền tố `${CLAUDE_PLUGIN_ROOT}/`. `validate.py` pass.

---

## D1 [P1]: `session-start.sh` vượt trần 10.000 ký tự, vòng lặp O(n²)

**Vấn đề (đã đo):**
1. Theo tài liệu hooks, `additionalContext` bị giới hạn 10.000 ký tự. Khi vượt mức, Claude Code lưu toàn bộ ra file và chỉ để lại đường dẫn cùng **2.000 ký tự đầu**, đồng thời *"doesn't ask Claude to read the file"*.
   - Chỉ riêng phần mở đầu cộng nội dung CLAUDE.md (6.994 ký tự) đã là **7.394 ký tự**.
   - Một `plan.md` 40 dòng, mỗi dòng 70 ký tự, đã đủ làm vượt trần. Khi đó **phần plan bị cắt mất hoàn toàn**, mà khôi phục plan chính là lý do hook này tồn tại.
2. Câu lệnh `open="$open$line"` nối chuỗi trong vòng lặp, làm thời gian chạy tăng theo bình phương kích thước file:

   | Số task chưa xong trong `todo.md` | Thời gian chạy hook |
   |---|---|
   | 500 | 0,44 s |
   | 2.000 | 3,3 s |
   | 5.000 | 16 s, vượt `timeout: 10` trong `hooks/hooks.json` |

   Khi hook bị timeout thì mất toàn bộ context.
3. `claude plugin validate` cảnh báo: *"CLAUDE.md at the plugin root is not loaded as project context"*. Còn README:92 lại khẳng định CLAUDE.md *"is loaded into every session"*.

**Sửa (chốt một phương án duy nhất):**
1. Tạo file mới `hooks/principles-brief.md`, **tối đa 1.500 ký tự**. Đây là bản tóm tắt 6 nguyên tắc (giống phần "Core principles" của README), **bắt đầu bằng dòng `# Engineering principles`** (test hiện có ở `validate.py:117` tìm chuỗi này), kết thúc bằng: *"Full rules: invoke the `principles` skill."* Không ghi `${CLAUDE_PLUGIN_ROOT}` trong file này: biến chỉ được thay trong body của skill, command và agent, còn hook in nguyên văn nên Claude sẽ thấy chuỗi chưa thay. Hook đọc file này thay vì đọc `../CLAUDE.md`.
2. Đặt ngân sách cho phần plan:
   - `plan.md`: tối đa 40 dòng **và** tối đa 3.000 ký tự.
   - `todo.md`: tối đa 30 dòng chưa xong **và** tối đa 2.000 ký tự. Khi chạm giới hạn thì **dừng ghép chuỗi**; chỉ tiếp tục đếm số task còn lại (vòng đếm chạy tuyến tính) và thêm dòng `… N more unchecked in tasks/todo.md`.
   - Kiểm tra ngân sách **trước khi ghép** mỗi dòng. Dòng nào làm vượt giới hạn ký tự thì không ghép (không cắt giữa dòng), và phần đó kết thúc tại đó.
   - Với các giới hạn này, tổng context luôn dưới khoảng 7.000 ký tự, cách trần một khoảng an toàn.
3. Sửa mọi chỗ còn mô tả hành vi cũ: README:17, README:21, README:92, bảng hook ở README:117, và comment đầu file `hooks/session-start.sh:3-4`.

**Test (`scripts/validate.py`, trong `check_hooks()`):**
- `plan.md` 100 dòng × 120 ký tự, cùng `todo.md` có 5.000 dòng `- [ ] …`: `len(additionalContext) < 9500`. Context có dòng `… more unchecked`. Các task đầu tiên vẫn có mặt.
- `principles-brief.md` dài tối đa 1.500 ký tự, và mỗi tiêu đề `## n. <title>` trong CLAUDE.md đều xuất hiện trong bản tóm tắt. Kiểm tra này giữ cho bản tóm tắt không lệch khỏi CLAUDE.md.
- **Không** viết test đo thời gian chạy, vì sẽ chập chờn trên CI. Giới hạn số dòng và số ký tự đã đủ bảo đảm vòng lặp không còn tăng theo bình phương.

---

## D3 [P2]: Cứng hoá `session-start.sh`, `stop-check.sh` và `block-no-verify.sh`

**Vấn đề (đã tái hiện):**
1. `escape_json` (`session-start.sh:24-29`) chỉ escape `\`, `"`, `\n`, `\r` và `\t`.
   - Khi `plan.md` chứa `\x0c` hoặc `\x07`, `json.loads` báo lỗi `Invalid control character`.
   - Theo tài liệu, Claude Code bỏ cả output nếu output trông như JSON nhưng parse lỗi. Nghĩa là **mất toàn bộ context**.
2. Pattern `*"- [ ]"*` (`session-start.sh:51`, `stop-check.sh:8`) khớp với cả câu văn kiểu `` Note: explain what `- [ ]` means ``.
3. Cả hai hook đọc `tasks/` theo thư mục hiện tại (`$PWD`). Tài liệu ghi *"Handlers run in the current directory"*, còn `CLAUDE_PROJECT_DIR` mới là *"the project root where the session started"*.
4. `block-no-verify.sh` so khớp trên **toàn bộ JSON nhận từ stdin**, gồm cả `cwd`, `description` và `transcript_path`. Hệ quả:
   - Lệnh `grep -rn -- "--no-verify" .` **bị chặn** khi `cwd` là `/home/u/github/app` và description nhắc tới "commit", nhưng **không bị chặn** khi `cwd` là `/home/u/src/app`.
   - Các trường hợp lọt qua (exit 0): `git commit -m "wip" -n`, `git commit -nm "wip"`, `git config core.hooksPath /dev/null`.
   - Trường hợp chặn oan (exit 2): `grep -rn "core.hooksPath=" hooks/ && git status`.

**Sửa:**
1. Trong `escape_json`, sau khi đã escape như cũ, **xoá** các ký tự điều khiển còn lại bằng cách **liệt kê từng ký tự**. Không dùng dạng khoảng như `[$'\x01'-$'\x08']`, vì khoảng ký tự trong bash phụ thuộc thứ tự collation của locale. Ví dụ:

   ```bash
   for c in $'\x01' $'\x02' $'\x03' $'\x04' $'\x05' $'\x06' $'\x07' $'\x08' $'\x0b' $'\x0c' \
            $'\x0e' $'\x0f' $'\x10' $'\x11' $'\x12' $'\x13' $'\x14' $'\x15' $'\x16' $'\x17' \
            $'\x18' $'\x19' $'\x1a' $'\x1b' $'\x1c' $'\x1d' $'\x1e' $'\x1f'; do s="${s//$c/}"; done
   ```

2. Ở cả hai hook, đổi cách đọc file:
   - Đặt `root="${CLAUDE_PROJECT_DIR:-.}"` và đọc `"$root/tasks/plan.md"`, `"$root/tasks/todo.md"`.
   - Chỉ khớp dòng mà `- [ ]` đứng đầu, cho phép khoảng trắng phía trước: `[[ $line =~ ^[[:space:]]*-\ \[\ \] ]]` (`[[ ]]` là lệnh dựng sẵn của bash, không cần `PATH`).
3. Sửa `block-no-verify.sh`:
   - **Chỉ lấy giá trị của `tool_input.command`.** Tìm `"command"`, bỏ qua khoảng trắng, rồi `:`, rồi khoảng trắng, rồi dấu `"` mở. Giá trị bắt đầu sau dấu `"` đó và kết thúc ở dấu `"` đầu tiên **không bị escape** (đứng sau một số chẵn dấu `\`). Phải chịu được cả dạng `{"command":"x"}` lẫn `{"command": "x"}` (dạng mặc định của `json.dumps`, mà `validate.py:156` đang dùng). Toàn bộ việc so khớp sau đó chỉ chạy trên chuỗi này. Nếu không tìm thấy `"command"` thì `exit 0`.
   - Thay pattern `*core.hooksPath=*` bằng hai trường hợp cụ thể, so khớp theo token:
     - `git -c core.hooksPath=<bất kỳ>` (như cũ);
     - `git config [--global|--local|--system|--worktree] core.hooksPath <value>`, tức là `config` theo sau bởi (tuỳ chọn) một cờ phạm vi, rồi token `core.hooksPath`, rồi thêm một token giá trị.
     - Mọi lần nhắc `core.hooksPath` khác (`git config --get core.hooksPath`, `grep -rn "core.hooksPath=" hooks/`, `git log -S core.hooksPath`) đều cho qua.
   - Với `commit`: `commit` là token ngay sau `git` và các global option của git (`-c <x>`, `-C <dir>`, `--no-pager`…). Quét các token từ sau `commit` cho tới `&&`, `||`, `;` hoặc `|` đầu tiên. Trong đoạn đó, chặn `-n` khi nó là một token riêng ở **bất kỳ vị trí nào**, và chặn các cờ gộp ngắn có chứa `n` như `-nm`, `-an`, `-anm`. **Không** áp dụng cho `push`, vì với `git push` thì `-n` nghĩa là `--dry-run`.
   - Cập nhật comment ở dòng 4: chữ `--no-verify` nằm trong commit message vẫn bị chặn, và đây là giới hạn được chấp nhận.

**Test (`check_hooks()`):**
- `plan.md` chứa `\x0c` và `\x07`: output vẫn là JSON hợp lệ.
- `todo.md` chỉ có dòng văn bản chứa `` `- [ ]` `` cộng với `- [x] Done`: không có thông báo nào về task chưa xong.
- Chạy hook từ thư mục con với `CLAUDE_PROJECT_DIR=<root>`: tìm thấy `tasks/`.
- **Cô lập môi trường:** `run_hook()` hiện truyền `env=None` (`validate.py:105-108`), nên hook kế thừa `CLAUDE_PROJECT_DIR` của người chạy. Sửa để mọi test hook đặt `CLAUDE_PROJECT_DIR` tường minh (bằng `tmp`) hoặc xoá biến này khỏi env.
- `block-no-verify.sh`:
  - Mỗi ca test chạy với cả payload mặc định của `json.dumps` lẫn dạng gọn `separators=(",", ":")`.
  - **Exit 0:** lệnh `grep -rn -- "--no-verify" .` với `cwd` là `/home/u/github/app` và description *"Find scripts that commit with --no-verify"*; `git push -n origin main`; `git config --get core.hooksPath`; `grep -rn "core.hooksPath=" hooks/ && git status`; `git commit -m x && git log -n 5`.
  - **Exit 2:** `git commit -m "wip" -n`; `git commit -nm "wip"`; `git commit -m "a \"quoted\" msg" -n` (kiểm tra cách bóc chuỗi có escape); `git config core.hooksPath /dev/null`; `git config --global core.hooksPath /dev/null`.
- Tất cả các ca test hiện có trong `validate.py` vẫn phải pass.

---

## D4 [P2]: `validate.py`, regex quét secret, cơ chế override agent

1. **`check_references()` (`scripts/validate.py:68-77`):** docstring hứa kiểm tra agent nhưng code không làm. Viết thêm phần kiểm tra thay vì sửa docstring:
   - (a) Mọi tên agent trong backtick ở `commands/*.md` và `skills/*/SKILL.md` phải có file `agents/<name>.md`. Để tránh bắt nhầm, chỉ xét các tên đứng trước chữ "agent" hoặc "subagent", hoặc nằm trong danh sách đánh số của `ship.md`.
   - (b) Mọi chỗ ghi ``Invoke the `<name>` skill`` phải có `skills/<name>/SKILL.md`.
   - (c) Chỉ quét `skills/`, `agents/` và `commands/`: mọi đường dẫn `${CLAUDE_PLUGIN_ROOT}/references/<file>` phải tồn tại, và gặp `references/` thiếu tiền tố này thì báo lỗi, để chặn D2 tái phát. Không quét README, CONTRIBUTING, CHANGELOG hay các file `.md` khác ở gốc, vì chúng nhắc `references/` hợp lệ.
2. **Regex quét secret** (`commands/commit.md:9` và `skills/commit/SKILL.md:46`):
   - Giữ nguyên `password|secret|api_key|token`, thêm `|PRIVATE KEY|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|\bsk-[A-Za-z0-9_-]{20,}|xox[baprs]-`. Lệnh quét chạy với `-i`, nên `sk-[A-Za-z0-9]` trần sẽ khớp `task-1`, `risk-free`, `disk-usage` và báo động gần như mọi diff; vì vậy cần `\b` và độ dài tối thiểu.
   - Thêm lệnh kiểm tra tên file: `git diff --staged --name-only | grep -E '(^|/)\.env|\.pem$|\.key$'`.
   - Hai file phải dùng cùng một biểu thức. Thêm vào `validate.py` một kiểm tra rằng hai chuỗi này giống hệt nhau.
3. **Cơ chế override agent:**
   - README:127 hứa rằng `.claude/agents/<name>.md` trong dự án sẽ "override" agent của devkit. Nhưng plugin agent mang namespace `devkit:<name>`, nên hai bên **không trùng tên**, và tài liệu không mô tả cơ chế override nào.
   - Sửa `commands/ship.md` mục Phase A cho rõ ràng: *"For each persona, use the project's `.claude/agents/<name>.md` agent if it exists, otherwise `devkit:<name>`."*
   - Sửa README:127 cho khớp.

**Test:** `validate.py` có test cho các kiểm tra mới, ví dụ dựng một cây thư mục tạm có reference sai và xác nhận nó báo lỗi. `python3 scripts/validate.py` pass trên repo thật.

---

## D5 [P2]: 11 cặp command và skill trùng tên

**Vấn đề:**
- 11 cặp trùng tên: `audit`, `build`, `commit`, `compound`, `debt`, `design-review`, `plan`, `review`, `ship`, `simplify`, `spec`. `claude plugin validate` liệt kê cả `skills: devkit:<x>` lẫn `commands: devkit:<x>`.
- Tài liệu skills chỉ có quy tắc ưu tiên cho trường hợp skill trùng tên với `.claude/commands/` (skill thắng). Trường hợp trùng **trong cùng một plugin** thì tài liệu không nói.
- Nếu skill thắng, các bước chỉ có trong command sẽ không bao giờ chạy. Ví dụ: Phase A gọi 3 subagent song song trong `commands/ship.md`.

**Đã kiểm chứng (2026-12-01, thay cho Bước 0):** trong một session thật, gõ `/devkit:design-review` nạp nội dung `commands/design-review.md`, và gọi `devkit:design-review` qua Skill tool cũng nạp đúng command đó. Danh sách skill hiển thị description của command. Vậy **command thắng trên cả hai đường**: thân của 11 `skills/<x>/SKILL.md` không bao giờ được nạp, và dòng ``Invoke the `<x>` skill`` trong command chỉ nạp lại chính command.

**Sửa (chốt, gộp về skill):**
- Gộp phần điều phối riêng của từng `commands/<x>.md` vào `skills/<x>/SKILL.md` (bỏ dòng ``Invoke the `<x>` skill``; giữ các chế độ đọc từ `$ARGUMENTS`, ví dụ `auto` của `build`). Giữ mỗi skill dưới khoảng 150 dòng (`CONTRIBUTING.md:38`). Rồi xoá 11 file command đó.
- Skill nào vượt 150 dòng sau khi gộp thì chuyển phần template hoặc ví dụ dài nhất sang `references/<x>-<topic>.md` và trỏ tới bằng `${CLAUDE_PLUGIN_ROOT}/references/...`. Đã biết: `ship` (113 + 45 ≈ 158 dòng) phải chuyển template Phase C ra ngoài. `skills/spec/SKILL.md` đã 162 dòng từ trước; để nguyên, ngoài phạm vi.
- **Giữ lại `commands/test.md`**, vì không trùng với skill nào.
- Cập nhật bảng trong README, phần `check_references()` của `validate.py` và CHANGELOG.

**Done khi:** `ls commands` chỉ còn `test.md`; `claude plugin validate .` không còn liệt kê `commands: devkit:<x>` cho 11 tên đó; `python3 scripts/validate.py` pass.

---

## 2. Không làm (đã chốt)

- Thêm `"agents"` vào `.claude-plugin/plugin.json`. Theo tài liệu manifest, khoá này *"Replaces the default `agents/` scan"*, và `validate` đã liệt kê đủ 4 agent.
- Bỏ qua các fenced code block trong `todo.md`. File này được skill `plan` sinh theo khuôn cố định.
- Bóc phần nằm trong dấu nháy để tránh chặn oan `--no-verify` xuất hiện trong commit message. Làm bằng bash thuần thì tốn công và dễ sai.

## 3. Backlog

- `.claude-plugin/plugin.json` khai báo `"hooks": "./hooks/hooks.json"`, trùng với file mặc định. Tài liệu ghi Claude Code *"merges whatever you declare with `hooks/hooks.json`"*, nhưng không nói có loại bỏ bản trùng hay không. `validate` chỉ liệt kê mỗi hook một lần. Nên kiểm tra bằng `/hooks` trong một session thật; nếu hook bị nạp hai lần thì xoá khoá này.
- Thêm icon cho plugin (cảnh báo `ICON_MISSING` khi chạy `claude plugin validate`).

## 4. Báo cáo sau mỗi task

1. Branch, commit SHA, danh sách file đã đổi và dòng đã thêm vào CHANGELOG.
2. Output thật của `python3 scripts/validate.py` và `claude plugin validate .`.
3. Những gì chưa kiểm tra (phần backlog về hook bị nạp hai lần) và rủi ro còn lại.
