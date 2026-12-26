# References: API / CLI リファレンス

Synapse A2A の API、CLI、設定の完全リファレンスです。

---

## 1. CLI コマンドリファレンス

### 1.1 コマンド一覧

```mermaid
flowchart TB
    synapse["synapse"]

    subgraph Shortcuts["ショートカット"]
        claude["claude"]
        codex["codex"]
        gemini["gemini"]
        opencode["opencode"]
        copilot["copilot"]
        dummy["dummy"]
    end

    subgraph Commands["サブコマンド"]
        start["start"]
        stop["stop"]
        team["team"]
        spawn["spawn"]
        kill["kill"]
        cleanup["cleanup"]
        jump["jump"]
        send_keys["send-keys"]
        rename["rename"]
        list["list"]
        send["send"]
        interrupt["interrupt"]
        broadcast["broadcast"]
        reply["reply"]
        trace["trace"]
        logs["logs"]
        instructions["instructions"]
        history["history"]
        external["external"]
        skills["skills"]
        config["config"]
        memory["memory"]
        agents["agents"]
        session["session"]
        approve["approve"]
        reject["reject"]
        init["init"]
        reset["reset"]
        auth["auth"]
        canvas["canvas"]
        multiagent["multiagent (map)"]
        watchdog["watchdog"]
    end

    subgraph Memory["memory サブコマンド"]
        mem_save["save"]
        mem_list["list"]
        mem_show["show"]
        mem_search["search"]
        mem_delete["delete"]
        mem_stats["stats"]
    end

    subgraph Instructions["instructions サブコマンド"]
        inst_show["show"]
        inst_files["files"]
        inst_send["send"]
    end

    subgraph External["external サブコマンド"]
        ext_add["add"]
        ext_list["list"]
        ext_remove["remove"]
        ext_send["send"]
        ext_info["info"]
    end

    subgraph History["history サブコマンド"]
        hist_list["list"]
        hist_show["show"]
        hist_search["search"]
        hist_cleanup["cleanup"]
        hist_stats["stats"]
        hist_export["export"]
    end

    subgraph Skills["skills サブコマンド"]
        sk_list["list"]
        sk_show["show"]
        sk_delete["delete"]
        sk_move["move"]
        sk_deploy["deploy"]
        sk_import["import"]
        sk_add["add"]
        sk_create["create"]
        sk_set["set"]
        sk_apply["apply"]
    end

    subgraph Agents["agents サブコマンド"]
        ag_list["list"]
        ag_show["show"]
        ag_add["add"]
        ag_delete["delete"]
    end

    subgraph Canvas["canvas サブコマンド"]
        cv_serve["serve"]
        cv_status["status"]
        cv_stop["stop"]
        cv_mermaid["mermaid"]
        cv_markdown["markdown"]
        cv_table["table"]
        cv_chart["chart"]
        cv_code["code"]
        cv_html["html"]
        cv_diff["diff"]
        cv_image["image"]
        cv_briefing["briefing"]
        cv_plan["plan"]
        cv_list["list"]
        cv_delete["delete"]
        cv_clear["clear"]
    end

    subgraph SessionCmds["session サブコマンド"]
        sess_save["save"]
        sess_list["list"]
        sess_show["show"]
        sess_restore["restore"]
        sess_delete["delete"]
    end

    subgraph MultiAgent["multiagent サブコマンド"]
        ma_init["init"]
        ma_list["list"]
        ma_show["show"]
        ma_run["run"]
        ma_status["status"]
        ma_stop["stop"]
    end

    synapse --> Shortcuts
    synapse --> Commands
    memory --> Memory
    instructions --> Instructions
    external --> External
    history --> History
    skills --> Skills
    agents --> Agents
    session --> SessionCmds
    canvas --> Canvas
    multiagent --> MultiAgent
```

---

### 1.2 synapse \<profile\>

インタラクティブモードでエージェントを起動します。

```bash
synapse <profile> [--name NAME] [--role ROLE] [--agent|-A ID_OR_NAME] [--skill-set SET] [--port PORT] [--no-setup] [--delegate-mode] [--worktree|-w [NAME]] [--branch|-b BRANCH]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `profile` | Yes | エージェントプロファイル名 |
| `--port` | No | サーバーポート（デフォルト: プロファイル別） |
| `--name NAME` | No | カスタムエージェント名 |
| `--role ROLE` | No | ロール説明（`@path` でファイル指定可、例: `@./roles/reviewer.md`） |
| `--agent ID_OR_NAME`, `-A` | No | 保存済みエージェント定義を使用（IDまたは表示名で指定）。名前・ロール・スキルセットを定義から解決。CLI引数で上書き可能 |
| `--skill-set SET` | No | スキルセットを指定 |
| `--no-setup` | No | 対話型セットアップをスキップ |
| `--delegate-mode` | No | マネージャー/委任者として起動（ファイル編集なし） |
| `--worktree [NAME]`, `-w` | No | Synapse ネイティブ worktree 分離で起動（`.synapse/worktrees/<name>/`）。NAME 省略時は自動生成。全エージェント対応 |
| `--branch BRANCH`, `-b` | No | worktree のベースブランチを指定（デフォルト: `origin/main`）。**`--worktree` を自動的に有効化** |

**例**:

```bash
synapse claude
synapse codex --port 8120
synapse gemini --port 8110
synapse claude --worktree my-feature              # worktree 分離で起動
synapse gemini -w                                 # 自動名で worktree 起動
synapse claude --worktree fix -b renovate/eslint  # 特定ブランチベースで worktree 起動

# 保存済みエージェント定義を使用
synapse claude --agent calm-lead                  # 保存済みIDで起動
synapse claude -A Claud                           # 表示名で起動（短縮フラグ）
synapse claude --agent calm-lead --role "一時的な上書き"  # CLI引数が優先
```

> **Note**: `--agent` で指定する保存済み定義の `profile` は、起動コマンドのプロファイルと一致する必要があります（例: `profile=gemini` の定義を `synapse claude` では使用不可）。

**ロールファイルの推奨ディレクトリ**:

| スコープ | パス | 用途 |
|---------|------|------|
| プロジェクト | `./roles/` | チームで共有するロール定義（Gitにコミット） |
| 個人 | `~/my-roles/` または `~/.synapse/roles/` | 個人用ロールテンプレート |

**デフォルトポート**:

| プロファイル | ポート |
|-------------|--------|
| claude | 8100-8109 |
| gemini | 8110-8119 |
| codex | 8120-8129 |
| opencode | 8130-8139 |
| copilot | 8140-8149 |
| dummy | 8190 |

---

### 1.3 synapse start

バックグラウンドでエージェントを起動します。

```bash
synapse start <profile> [--port PORT] [--foreground]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `profile` | Yes | エージェントプロファイル名 |
| `--port` | No | サーバーポート |
| `--foreground`, `-f` | No | フォアグラウンドで起動 |

**例**:

```bash
synapse start claude --port 8100
synapse start codex --foreground
```

**ログ出力先**: `~/.synapse/logs/<profile>.log`

---

### 1.4 synapse stop

実行中のエージェントを停止します。

```bash
synapse stop <profile|id>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `profile` または `id` | Yes | 停止するプロファイル名、またはエージェントID |
| `--all`, `-a` | No | 指定したプロファイルの全インスタンスを停止（ID指定時は無視） |

**動作**:
1. Registry からエージェントを検索（ID完全一致またはプロファイル名）
2. PID に SIGTERM を送信
3. Registry から登録解除

---

### 1.5 synapse list

実行中のエージェント一覧を Rich TUI で表示します。alternate screen 上で描画するため、再描画が安定します。ファイルウォッチャーにより、エージェントのステータス変更時に自動更新されます。

```bash
synapse list              # Rich TUI（デフォルト）
synapse list --json       # JSON 配列出力（AI/スクリプト向け）
```

**`--json` フラグ**: JSON 配列としてエージェント一覧を出力します。各オブジェクトには `agent_id`, `agent_type`, `name`, `role`, `skill_set`, `port`, `status`, `pid`, `working_dir`, `endpoint`, `transport`, `current_task_preview`, `task_received_at`, `uptime_seconds`, `input_required_tasks`, `summary`, `is_orphan`, `spawned_by`、および任意で `editing_file` が含まれます。`agent_id` / `status` / `current_task_preview` / `task_received_at` / `uptime_seconds` / `input_required_tasks` の 6 フィールドは共有ビューヘルパー（`synapse/commands/_agent_view.py` の `build_agent_json_view` / `CANONICAL_JSON_FIELDS`）で生成され、`synapse status <target> --json` でも同一の shape と semantics で公開されます（[#708](https://github.com/s-hiraoku/synapse-a2a/pull/708)）。`status` は machine-readable な enum 値で、`synapse list` のテーブル列に付く ` [ORPHAN]` 注釈は JSON では除去されます（オーファン判定には `is_orphan` を参照してください）。

**オーファン注釈**: 親エージェント（`spawned_by`）が消失または PID が生存していない子エージェントは、Rich TUI の STATUS 列に ` [ORPHAN]` サフィックスが付加され、`--json` 出力では `is_orphan: true` と対応する `spawned_by` が返されます。`SYNAPSE_ORPHAN_IDLE_TIMEOUT=<seconds>` を設定すると、`synapse list` 実行時に長時間 READY のオーファンが自動的に reap されます（デフォルト: 無効）。明示的な回収は `synapse cleanup` を使用してください。

**出力形式（Rich TUI）**:

```
╭─────────────── Synapse A2A v0.2.30 - Agent List ───────────────╮
│ ╭───┬──────────────────────┬──────────┬────────────┬───────────┬───────────┬────────────┬──────────────╮ │
│ │ # │ ID                   │ NAME     │ STATUS     │ CURRENT   │ TRANSPORT │ WORKING_DIR│ EDITING_FILE │ │
│ ├───┼──────────────────────┼──────────┼────────────┼───────────┼───────────┼────────────┼──────────────┤ │
│ │ 1 │ synapse-claude-8100  │ my-claude│ PROCESSING │ Reviewing │ UDS→      │ project    │ auth.py      │ │
│ │ 2 │ synapse-gemini-8110  │ -        │ PROCESSING │ -         │ →UDS      │ other      │ -            │ │
│ │ 3 │ synapse-codex-8120   │ tester   │ READY      │ -         │ -         │ third      │ -            │ │
│ ╰───┴──────────────────────┴──────────┴────────────┴───────────┴───────────┴────────────┴──────────────┘ │
╰────────────────────── Last updated: 2024-01-15 10:30:45 ─────────────────────╯
[1-3/↑↓: select] [Enter/j: jump] [K: kill] [/: filter] [ESC: clear] [q: quit]
```

**キーボード操作**:

| キー | アクション |
|------|----------|
| 1-9 | エージェント行を選択 |
| ↑/↓ | エージェント行をナビゲート |
| Enter / j | 選択したエージェントのターミナルにジャンプ |
| K | 選択したエージェントを終了（確認ダイアログあり） |
| / | TYPE / NAME / WORKING_DIR でフィルタ |
| ESC | フィルタ/選択解除 |
| q | 終了 |

| 列 | 説明 |
|----|------|
| ID | ランタイムID（例: `synapse-claude-8100`） |
| NAME | カスタム名 |
| TYPE | エージェントタイプ（プロファイル名） |
| ROLE | エージェントの役割説明 |
| STATUS | 現在の状態（例: READY/PROCESSING/WAITING/WAITING_FOR_INPUT/SENDING_REPLY/RATE_LIMITED/DONE/SHUTTING_DOWN） |
| TRANSPORT | 通信中の方式 |
| CURRENT | 現在のタスクプレビュー |
| WORKING_DIR | 作業ディレクトリ |
| SKILL_SET | 適用されているスキルセット名 |
| EDITING_FILE | 編集中のファイル（File Safety 有効時のみ表示） |

**Note**: 行を選択すると詳細パネルが表示され、Port/PID/Endpoint/フルパスなどが確認できます。
**Note**: `synapse status <agent>` の Recent Messages は、指定したエージェントが送信元または受信先として関与した履歴だけを表示します。0.31.0 以降、親プロセス側からの `synapse send` 観測も recent_messages に含まれ ([#659](https://github.com/s-hiraoku/synapse-a2a/issues/659) / [#662](https://github.com/s-hiraoku/synapse-a2a/pull/662))、タイムスタンプはミリ秒精度で一意化されます ([#661](https://github.com/s-hiraoku/synapse-a2a/issues/661) / [#666](https://github.com/s-hiraoku/synapse-a2a/pull/666))。送信側プレースホルダで `output_text` が上書きされる問題も解消済みです ([#660](https://github.com/s-hiraoku/synapse-a2a/issues/660) / [#663](https://github.com/s-hiraoku/synapse-a2a/pull/663))。

**TRANSPORT 列の値**:

| 値 | 説明 |
|----|------|
| `UDS→` | UDS（Unix Domain Socket）で送信中 |
| `TCP→` | TCP/HTTP で送信中 |
| `→UDS` | UDS で受信中 |
| `→TCP` | TCP で受信中 |
| `-` | 通信なし |

---

### 1.5.1 synapse team start

複数エージェントを分割ペインで起動します。

**デフォルト動作**: 1番目のエージェントが現在のターミナルを引き継ぎ（handoff）、2番目以降が新しいペインで起動します。**デフォルトで `--worktree` 分離が有効**です（`--no-worktree` でオプトアウト可能）。

```bash
synapse team start <agent_spec1> <agent_spec2> ... [--layout split|horizontal|vertical] [--all-new] [--no-worktree] [-- tool_args...]
```

**エージェント指定（agent_spec）の形式**:

- `profile`: エージェントプロファイル名（例: `claude`）
- `saved_agent_id`: 保存済みエージェントID（例: `steady-builder`）
- `saved_agent_name`: 保存済みエージェント名（例: `expert`）
- `profile:name`: 名前を指定
- `profile:name:role`: 名前とロールを指定
- `profile:name:role:skill_set`: 名前、ロール、スキルセットを指定
- `profile:name:role:skill_set:port`: 名前、ロール、スキルセット、ポートを指定

| 引数 | 必須 | 説明 |
|------|------|------|
| `agents` | Yes | 起動するエージェントスペック（複数指定） |
| `--layout` | No | ペインレイアウト (`split`, `horizontal`, `vertical`) |
| `--all-new` | No | 全エージェントを新しいペインで起動（現在のターミナルは残る） |
| `--worktree [NAME]`, `-w` | No | Synapse ネイティブ worktree 分離（各エージェントが個別の worktree を取得）。NAME 指定時はプレフィックスとして使用。全エージェント対応。**デフォルトで有効** |
| `--no-worktree` | No | worktree 分離を無効化（デフォルトの worktree をオプトアウト） |
| `-- tool_args...` | No | `--` の後の引数はすべて起動される CLI ツールに渡される（例: `-- --dangerously-skip-permissions`） |

**対応ターミナル**:
- `tmux`
- `iTerm2`
- `Terminal.app`（タブで起動）
- `Ghostty`（AppleScript Cmd+D による分割ペイン）
  - **制約**: Ghostty は AppleScript でフォーカス中のウィンドウ/タブを対象にするため、`spawn` や `team start` の実行中にタブを切り替えると、意図しないタブにエージェントがスポーンされます。コマンド完了まで操作を待ってください。
- `zellij`

**例**:

```bash
synapse team start claude gemini codex              # claude=ここ、他=新ペイン
synapse team start steady-builder gemini              # saved_agent_id で起動
synapse team start Cody gemini:Gem              # saved_agent_name + profile:name の混合指定
synapse team start claude gemini --layout horizontal
synapse team start claude gemini --all-new          # 全員新ペイン
synapse team start claude gemini -- --dangerously-skip-permissions  # ツール引数を渡す
synapse team start claude gemini                    # デフォルトで worktree 分離が有効
synapse team start claude gemini --no-worktree      # worktree を無効化
synapse team start claude gemini --worktree task    # 名前プレフィックス指定（task-claude-0, task-gemini-1）
# Claude Code 固有の --worktree（従来の方法、Claude のみ対応）:
synapse team start claude -- --worktree
```

**重複名ガード**:
- `team start` は起動前に custom name の重複を検証し、重複時はエラー終了します
- 保存済みエージェントを指定した場合も、解決後の `name` で同じ重複検証を行います

---

### 1.5.2 synapse spawn

**サブエージェント委任コマンド。** 親が子エージェントを生成し、サブタスクを委任します（コンテキスト保護・効率化・精度向上のため）。ライフサイクル: spawn → send → evaluate → kill。ユーザーがエージェント数を指定した場合はそれに従い（最優先）、指定がなければ親がタスク構造から判断します。詳細は `guides/usage.md` の「2.2.3 エージェント単体起動」を参照。

```bash
synapse spawn <profile|saved_agent_id|saved_agent_name> [--port PORT] [--name NAME] [--role ROLE] [--skill-set SET] [--terminal TERM] [--worktree [NAME]] [--branch BRANCH] [--no-auto-approve] [--task MESSAGE] [--task-file PATH] [--task-timeout N] [--wait|--notify|--silent] [-- tool_args...]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `profile` | Yes | エージェントプロファイル名、または保存済みエージェントの ID / 名前 |
| `--port` | No | サーバーポート |
| `--name` | No | カスタム名 |
| `--role` | No | ロール説明（`@path` でファイルから読み込み可） |
| `--skill-set` | No | スキルセット名 |
| `--terminal` | No | 使用するターミナル (`tmux`, `iterm2`, `terminal_app`, `ghostty`, `vscode`, `zellij`) |
| `--worktree [NAME]`, `-w` | No | Synapse ネイティブ worktree 分離（`.synapse/worktrees/<name>/`）。NAME 省略時は自動生成。全エージェント対応 |
| `--branch BRANCH`, `-b` | No | worktree のベースブランチを指定（デフォルト: `origin/main`）。**`--worktree` を自動的に有効化** |
| `--no-worktree` | No | worktree 分離を無効化 |
| `--task MESSAGE` | No | spawn 後、エージェントが READY になったら自動的にタスクメッセージを送信（`--task-file` と排他） |
| `--task-file PATH` | No | ファイルからタスクメッセージを読み込み（`-` で stdin から読み込み）。`--task` と排他 |
| `--task-timeout N` | No | タスク送信前のエージェント READY 待機秒数（デフォルト: 30） |
| `--wait` / `--notify` / `--silent` | No | タスク送信時のレスポンスモード（`synapse send` と同じ） |
| `-- tool_args...` | No | `--` の後の引数はすべて起動される CLI ツールに渡される（例: `-- --dangerously-skip-permissions`） |

**動作**:
- 新しいペイン/ウィンドウでエージェントを起動（デフォルトで `layout="auto"`＝スポーンゾーンタイリング。最初の spawn でゾーンペインを作成し、以降の spawn はそのゾーン内でタイリング。2つ目以降の spawn で自動的に `tmux select-layout tiled` が適用され、ペインが均等配置される）
- 自動的に `--no-setup --headless` フラグを付与（対話型セットアップと承認のスキップ）
- 起動成功後、エージェント ID とポートを出力
- 親エージェントは `synapse list` で READY 確認後にタスクを送信し、結果評価後に `synapse kill -f` で終了させる
- `--task` / `--task-file` を指定すると、READY 待機（`--task-timeout` 秒、デフォルト30秒）後に自動的に `synapse send` を実行。spawn → send のワンステップ化
- `--name` が既存エージェントと重複する場合は起動前にエラー終了

**保存済みエージェント解決**:
- 引数が `claude/codex/gemini/opencode/copilot` のいずれかならプロファイルとして起動
- それ以外は `synapse agents` で保存した定義を **ID 完全一致 → 名前完全一致** の順で解決して起動

---

### 1.5.3 synapse agents

保存済みエージェント定義（再利用可能な起動テンプレート）を管理します。

```bash
synapse agents list
synapse agents show <id-or-name>
synapse agents add <id> --name <name> --profile <profile> [--role <role>] [--skill-set <set>] [--scope project|user]
synapse agents delete <id-or-name>
```

| コマンド | 説明 |
|---------|------|
| `list` | 保存済みエージェント一覧を表示（TTY では Rich TUI テーブル） |
| `show` | 1件の詳細を表示 |
| `add` | 定義を作成/更新（`id` は petname 形式: 小文字+ハイフン区切り、例: `sharp-checker`, `calm-lead`） |
| `delete` | ID または名前で削除 |

**使用方法**:

保存済み定義は以下の 3 つの方法で使用できます：

```bash
# 1. プロファイルショートカットで使用（--agent / -A）
synapse codex --agent sharp-checker              # IDで起動
synapse codex -A Rex                             # 表示名で起動
synapse codex --agent sharp-checker --role "上書き"  # CLI引数が優先

# 2. spawn で使用
synapse spawn sharp-checker
synapse spawn Rex --role "一時的なロール"

# 3. team start で使用
synapse team start sharp-checker steady-builder
```

**例（Rex）**:

```bash
synapse agents add sharp-checker --name Rex --profile codex --role @./roles/tester.md --skill-set developer --scope project
synapse agents list
synapse agents show Rex
synapse codex --agent sharp-checker     # --agent で起動
synapse spawn Rex                       # spawn で起動
```

**保存先とスコープ**:

| スコープ | パス | 優先順位 |
|---------|------|---------|
| Project | `.synapse/agents/*.agent` | 高（優先） |
| User | `~/.synapse/agents/*.agent` | 低（フォールバック） |

IDが重複する場合、Project スコープが User スコープより優先されます。チーム共有の定義は Project、個人用テンプレートは User に保存してください。

**.agent ファイルの内部フォーマット**（key=value形式）:

```ini
id=sharp-checker
name=Rex
profile=codex
role=@roles/tester.md
skill_set=developer
```

**終了時保存プロンプト**:
- 対話起動の終了時に「このエージェント定義を保存するか」を確認します
- 無効化する場合: `SYNAPSE_AGENT_SAVE_PROMPT_ENABLED=false`
- 実際のプロンプト:
  `Save this agent definition for reuse? [y/N]:`
- `--headless` / 非TTY環境では表示されません
- `synapse stop ...` / `synapse kill ...` で停止した場合は表示されません

---

### 1.6 synapse send

エージェントにメッセージを送信します。

```bash
synapse send <target> <message|--message-file PATH|--task-file PATH|--stdin> [--from AGENT_ID] [--priority N] [--attach PATH] [--wait | --notify | --silent]
```

**ターゲット指定方法**:

| 形式 | 例 | 説明 |
|-----|---|------|
| カスタム名 | `my-claude` | 最優先、レジストリの名前でマッチ |
| フルランタイムID | `synapse-claude-8100` | 完全なランタイムID |
| タイプ-ポート | `claude-8100` | 同タイプが複数ある場合 |
| エージェントタイプ | `claude` | 単一インスタンスの場合のみ |

| 引数 | 必須 | 説明 |
|------|------|------|
| `target` | Yes | 送信先エージェント（上記形式） |
| `message` | No | メッセージ内容（positional / `--message-file` / `--task-file` / `--stdin` のいずれか） |
| `--message-file`, `-F` | No | ファイルからメッセージ読み込み（`-` で stdin） |
| `--task-file`, `-T` | No | タスクファイル（Markdown 等）からメッセージ読み込み（`-` で stdin）。`--message-file` と同じ読み込みロジックだがタスク指示用途を明示する別名 |
| `--stdin` | No | 標準入力からメッセージ読み込み |
| `--from`, `-f` | No | 送信元エージェントID（省略可: `SYNAPSE_AGENT_ID` から自動検出） |
| `--priority`, `-p` | No | 優先度 1-5（デフォルト: 3） |
| `--attach`, `-a` | No | ファイル添付（複数指定可） |
| `--wait` | No | 同期待機モード - 送信側がブロックして `synapse reply` を待つ |
| `--notify` | No | 非同期通知モード - タスク完了時に通知を受け取る（デフォルト） |
| `--silent` | No | ワンウェイモード - 送りっぱなし、返信・通知不要 |
| `--force` | No | 作業ディレクトリの不一致チェックをバイパスして送信（同一リポジトリのワークツリー間では不要） |

**Note**: `a2a.flow=auto`（デフォルト）の場合、フラグなしは `--notify`（非同期通知）になります。
**Note**: `--silent` でも受信側完了時に sender 側 history のステータスは best-effort で更新されます（`sent` → `completed` / `failed` / `canceled`、通知不達時は `sent` のまま）。
**Note**: メッセージの入力元は **positional / `--message-file` / `--task-file` / `--stdin` のいずれか1つ** を指定します。`--message-file` / `--task-file` / `--stdin` を使う場合はバックティック等の shell 展開警告は表示されません（ファイル・標準入力経由のコンテンツは shell によって展開されないため）。
**Note**: 送信元の CWD とターゲットの `working_dir` が異なる場合、警告を表示して終了コード 1 で終了します。ただし、ワークツリーの関係（親リポジトリ ↔ 子ワークツリー、兄弟ワークツリー）は自動検出されるため `--force` は不要です。異なるプロジェクトの場合のみ `--force` でバイパスしてください。
**Note**: 送信元エージェントが特定できない場合（`SYNAPSE_AGENT_ID` 未設定かつ PID マッチングも失敗）、`Warning: Could not identify sender agent. Set SYNAPSE_AGENT_ID or use --from.` を表示します。サンドボックス環境では `--from` を明示指定してください。
**Note**: `local send failed` エラー時は `SYNAPSE_LOG_LEVEL=DEBUG` を設定して再実行すると、HTTP ステータス等の詳細ログが出力されます（UDS/TCP 接続失敗、HTTP 409 "Agent busy" 等）。
**Note**: 配信前ウェイト — ターゲットが PROCESSING の場合は最大 30 秒 idle を待ち、READY の場合はデフォルト 2 秒の遅延を入れてから配信します (`SYNAPSE_SEND_READY_DELAY` で上書き可、ユーザーの入力中テキスト保護目的、[#467](https://github.com/s-hiraoku/synapse-a2a/issues/467) / [#642](https://github.com/s-hiraoku/synapse-a2a/pull/642))。READY ディレイ中にターゲットが PROCESSING に遷移した場合は即時送信。`--force` / priority 5 / `--silent` ではどちらもスキップされます。
**Note**: outbound A2A send/reply POST 中、送信元は一時的に `SENDING_REPLY` になります。完了後は直前のステータスへ戻り、`DONE` / `SHUTTING_DOWN` / `RATE_LIMITED` は上書きされません。

**レスポンスモードの使い分け**:

| メッセージ種類 | モード | 例 |
|---------------|--------|-----|
| 質問 | `--wait` | "現在のステータスは？" |
| 分析依頼 | `--wait` | "このコードをレビューして" |
| 結果を期待するタスク | `--notify` | "テストを実行して結果を報告して" |
| 委任タスク（fire-and-forget） | `--silent` | "このバグを修正してコミットして" |
| 通知 | `--silent` | "FYI: ビルドが完了しました" |

デフォルトは `--notify`（非同期通知）です。

**例**:

```bash
# 結果を期待するタスク（非同期通知 - デフォルト）
synapse send codex "結果を教えて" --notify

# 同期待機（レスポンスを待つ）
synapse send codex "進捗を報告して" --wait

# 委任タスク、fire-and-forget
synapse send codex "設計して" --silent

synapse send claude "Hello!"                                  # --from 自動検出
synapse send claude-8100 "Hello"                               # 同タイプが複数の場合
synapse send gemini "止まれ" -p 5
synapse send codex --message-file ./message.txt --silent
synapse send codex --task-file ./tasks/auth.md --notify       # タスクファイルからメッセージ読み込み
synapse send codex -T ./tasks/auth.md --notify                # -T は --task-file の短縮形
echo "from stdin" | synapse send codex --stdin --silent
synapse send codex "このファイルを見て" -a ./a.py -a ./b.txt --silent
synapse send codex "設計して" --force                           # 異なるプロジェクトのエージェントに送信（同一リポのワークツリーなら不要）
synapse send claude "Hello!" --from synapse-codex-8121         # 明示指定（サンドボックス環境向け）
```

---

### 1.6.1 synapse broadcast

現在の作業ディレクトリ（`working_dir`）と一致する全エージェントにメッセージを送信します。

```bash
synapse broadcast <message> [--from AGENT_ID] [--priority N] [--wait | --notify | --silent]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `message` | Yes | 一括送信するメッセージ |
| `--from`, `-f` | No | 送信元エージェントID（省略可: 自動検出。指定時は送信元自身を除外） |
| `--priority`, `-p` | No | 優先度 1-5（デフォルト: 1） |
| `--wait` | No | 同期待機モード - 各送信先で応答待ち |
| `--notify` | No | 非同期通知モード - 各送信先の完了通知を受け取る（デフォルト） |
| `--silent` | No | ワンウェイモード - 各送信先へ送りっぱなし |

**一致ルール**:
- `Path.cwd().resolve()` と各エージェントの `working_dir` 実パスが完全一致した場合のみ対象
- 対象が0件の場合はエラー終了
- 一部失敗しても残りには送信を継続し、最後に `Sent` / `Failed` を表示

**例**:

```bash
synapse broadcast "進捗を報告してください"                       # --from 自動検出（自身を除外）
synapse broadcast "緊急確認" -p 4 --wait
synapse broadcast "FYI: CI通過" --silent
```

---

### 1.6.2 synapse interrupt

エージェントにソフト割り込みメッセージを送信します。`synapse send <target> <message> -p 4 --silent` の簡易コマンドです。

```bash
synapse interrupt <target> <message> [--from AGENT_ID] [--force]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `target` | Yes | 送信先エージェント（名前、ID、タイプ等） |
| `message` | Yes | 割り込みメッセージ |
| `--from`, `-f` | No | 送信元エージェントID（省略可: 自動検出） |
| `--force` | No | 作業ディレクトリの不一致チェックをバイパスして送信（同一リポジトリのワークツリー間では不要） |

**動作**: 優先度 5 で fire-and-forget メッセージを送信します。応答は待ちません。送信元の CWD とターゲットの `working_dir` が異なる場合、警告を表示して終了コード 1 で終了します。ただし、同一リポジトリのワークツリー関係は自動検出されるため `--force` は不要です。異なるプロジェクトの場合のみ `--force` でバイパスしてください。

**例**:

```bash
synapse interrupt claude "Stop and review"
synapse interrupt gemini "Check status"                           # --from 自動検出
synapse interrupt claude "Stop" --force   # 異なるプロジェクトのエージェントに送信
```

---

### 1.7 synapse reply

最後に受信したA2Aメッセージに返信します。Synapseは返信を期待するメッセージの送信者情報を自動的に追跡します。

`synapse reply` は Synapse-tracked incoming message（例: `[REPLY EXPECTED]` または `synapse send --wait` 由来）にだけ使います。user-pasted A2A text には返信先スタックがないため、会話を続ける場合は use `synapse send`。

```bash
synapse reply [message|--message-file PATH|--stdin] [--from AGENT_ID] [--to SENDER_ID] [--list-targets] [--fail REASON]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `message` | No | 返信メッセージ内容（`--message-file` / `--stdin` / `--list-targets` 使用時は省略可） |
| `--message-file`, `-F` | No | ファイルから返信メッセージを読み込み（`-` で stdin）。バックティックやコードブロックを含む長文返信で shell 展開を回避するために使用 |
| `--stdin` | No | 標準入力から返信メッセージを読み込み |
| `--from`, `-f` | No | 送信元エージェントID（省略可: 自動検出。サンドボックス環境で必要な場合あり） |
| `--to` | No | 返信先の sender_id を指定（複数の送信者がいる場合に使用） |
| `--list-targets` | No | 返信可能なターゲット一覧を表示して終了 |
| `--fail` | No | 通常のテキスト返信の代わりに失敗返信を送信（理由を指定） |

**Note**: `synapse reply` は `synapse send` と同様に positional / `--message-file` / `--stdin` のいずれか1つでメッセージ本文を指定できます。`synapse send` の他のフラグ（`--priority`、`--wait` / `--notify` / `--silent`、`--attach` 等）は意図的にミラーされておらず、返信は常に priority 3 / silent モードで送信されます。

**例**:

```bash
# 最新の送信者に返信（デフォルト LIFO）
synapse reply "分析結果です..."

# 特定の送信者に返信
synapse reply "タスク完了しました" --to synapse-claude-8100

# 返信可能なターゲットを確認
synapse reply --list-targets

# 失敗を返信
synapse reply --fail "クォータ超過のため処理できませんでした"

# ファイルから長文返信を送信（バックティックやコードブロックを含む場合に推奨）
synapse reply --message-file /tmp/review-result.md

# 標準入力から返信
cat ./review.md | synapse reply --stdin
```

**動作**:
1. 自身のエージェントの返信追跡マップから送信者情報を取得（`--to` 指定時は特定の送信者を取得）
2. 送信者のエンドポイントに返信を送信
3. 成功後、送信者情報を削除

**`--to` 指定時の診断メッセージ** ([#690](https://github.com/s-hiraoku/synapse-a2a/issues/690) / [#698](https://github.com/s-hiraoku/synapse-a2a/pull/698)): `--to <sender_id>` が reply スタックに見つからない場合、エラーメッセージは 3 ケースを区別します。
- 送信者ミスマッチ（スタックは空でないが指定 ID が無い）: `No reply target for sender '<id>'. Stack has: A, B, C`（現在スタックにある送信者を列挙）
- 空スタック: `No reply target for sender '<id>'. Reply stack is empty.`
- `/reply-stack/list` が利用不可（旧バイナリ等）: 従来の汎用メッセージ `No reply target. No pending messages to reply to.` にフォールバック

診断は best-effort で、`/reply-stack/list` 自体が timeout / 接続失敗 / 非 200 を返した場合は静かにフォールバックして exit 1 になります。

---

### 1.7.1 synapse trace

タスクIDに対して、task history と file-safety の変更履歴（同一 task_id）をまとめて表示します。

```bash
synapse trace <task_id>
```

**例**:

```bash
synapse trace 4d5e61ee-be97-4922-bdbd-ac1108b8d1c9
```

---

### 1.8 synapse logs

エージェントのログを表示します。

```bash
synapse logs <profile> [-f] [-n LINES]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `profile` | Yes | プロファイル名 |
| `-f`, `--follow` | No | リアルタイム追跡 |
| `-n`, `--lines` | No | 表示行数（デフォルト: 50） |

**例**:

```bash
synapse logs claude
synapse logs codex -f
synapse logs gemini -n 100
```

---

### 1.9 synapse instructions

初期インストラクションを管理・送信します。

```bash
synapse instructions <command> [options]
```

#### 1.9.1 synapse instructions show

エージェントのインストラクション内容を表示します。

```bash
synapse instructions show [agent_type]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `agent_type` | No | エージェントタイプ（claude, gemini, codex）。省略時はデフォルト設定を表示 |

**例**:

```bash
synapse instructions show
synapse instructions show claude
synapse instructions show gemini
```

#### 1.9.2 synapse instructions files

エージェントが読み込むインストラクションファイル一覧を表示します。

```bash
synapse instructions files [agent_type]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `agent_type` | No | エージェントタイプ。省略時はデフォルト設定を表示 |

**例**:

```bash
synapse instructions files claude
```

**出力例**:

```
Instruction files for 'claude':
  - .synapse/default.md
```

ファイルの場所に応じて `.synapse/`（プロジェクト）または `~/.synapse/`（ユーザー）が表示されます。

#### 1.9.3 synapse instructions send

実行中のエージェントに初期インストラクションを送信します。

```bash
synapse instructions send <target> [--preview]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `target` | Yes | 送信先（プロファイル名またはエージェントID） |
| `--preview`, `-p` | No | 実際に送信せずプレビューのみ表示 |

**例**:

```bash
# プロファイル名で送信
synapse instructions send claude

# エージェントIDで送信
synapse instructions send synapse-claude-8100

# プレビュー（送信しない）
synapse instructions send claude --preview
```

**ユースケース**:

| シチュエーション | コマンド |
|----------------|----------|
| `--resume` 後に A2A 機能が必要になった | `synapse instructions send claude` |
| エージェントがインストラクションを忘れた | `synapse instructions send <agent>` |
| 送信前に内容を確認したい | `synapse instructions send <agent> --preview` |

---

### 1.10 synapse external

外部 Google A2A エージェントを管理します。

```bash
synapse external <command> [options]
```

#### 1.10.1 synapse external add

外部エージェントを発見して登録します。

```bash
synapse external add <url> [--alias ALIAS]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `url` | Yes | エージェントの URL |
| `--alias`, `-a` | No | ショートネーム（省略時は自動生成） |

**例**:

```bash
synapse external add https://agent.example.com
synapse external add http://localhost:9000 --alias myagent
```

#### 1.10.2 synapse external list

登録済み外部エージェントの一覧を表示します。

```bash
synapse external list
```

**出力形式**:

```
ALIAS           NAME                 URL                                      LAST SEEN
------------------------------------------------------------------------------------------
myagent         My Agent             http://localhost:9000                    2024-01-15T10:30:00
example         Example Agent        https://agent.example.com                Never
```

#### 1.10.3 synapse external remove

外部エージェントを登録解除します。

```bash
synapse external remove <alias>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `alias` | Yes | 削除するエージェントの alias |

#### 1.10.4 synapse external send

外部エージェントにメッセージを送信します。

```bash
synapse external send <alias> <message> [--wait]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `alias` | Yes | 送信先エージェントの alias |
| `message` | Yes | メッセージ内容 |
| `--wait`, `-w` | No | 完了を待つ |

**例**:

```bash
synapse external send myagent "Hello!"
synapse external send myagent "Process this" --wait
```

#### 1.10.5 synapse external info

外部エージェントの詳細情報を表示します。

```bash
synapse external info <alias>
```

**出力例**:

```
Name: My Agent
Alias: myagent
URL: http://localhost:9000
Description: An example agent
Added: 2024-01-15T10:00:00Z
Last Seen: 2024-01-15T10:30:00Z

Capabilities:
  streaming: False
  multiTurn: True

Skills:
  - chat
    Send messages to the agent
  - analyze
    Analyze provided content
```

---

### 1.11 synapse skills

スキルの発見・管理・デプロイを行います。引数なしで TUI モードが起動します。

```bash
synapse skills [subcommand]
```

**TUI モード（引数なし）**では以下のフローで操作します：

1. トップメニュー → **Manage Skills** を選択
2. **スコープ選択**（Synapse / User / Project）— PLUGIN スコープは除外
3. 選択したスコープのスキル一覧 — 各行に `[C✓ A✓]` インジケーター付き
4. スキル詳細 — Deploy Status セクションで User/Project 両スコープの全エージェントへのデプロイ状態を表示

**エージェントディレクトリインジケーター**:

| 記号 | ディレクトリ | 対象エージェント |
|------|-------------|-----------------|
| **C** | `.claude/skills/` | Claude |
| **A** | `.agents/skills/` | Codex, OpenCode, Copilot, Gemini |

`✓` = 存在する、`·` = 存在しない

#### 1.11.1 synapse skills list

発見されたスキルを一覧表示します。

```bash
synapse skills list [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | フィルタするスコープ（`synapse`, `user`, `project`, `plugin`） |

#### 1.11.2 synapse skills show

スキルの詳細情報を表示します。

```bash
synapse skills show <name> [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキル名 |
| `--scope` | No | 対象スコープ |

#### 1.11.3 synapse skills delete

スキルを削除します。Plugin スコープのスキルは削除できません。

```bash
synapse skills delete <name> [--force] [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキル名 |
| `--force` | No | 確認なしで削除 |
| `--scope` | No | 対象スコープ |

#### 1.11.4 synapse skills move

スキルを別のスコープに移動します。

```bash
synapse skills move <name> --to <scope>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキル名 |
| `--to` | Yes | 移動先スコープ（`user`, `project`） |

#### 1.11.5 synapse skills deploy

中央ストア（`~/.synapse/skills/`）からエージェントディレクトリにスキルをデプロイします。

```bash
synapse skills deploy <name> [--agent AGENTS] [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキル名 |
| `--agent` | No | 対象エージェント（カンマ区切り: `claude,codex,gemini`） |
| `--scope` | No | デプロイスコープ（`user` または `project`、デフォルト: `user`） |

**例**:

```bash
synapse skills deploy code-quality --agent claude,codex --scope project
```

#### 1.11.6 synapse skills import

エージェントディレクトリのスキルを中央ストアにインポートします。

```bash
synapse skills import <name> [--from SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキル名 |
| `--from` | No | インポート元スコープ（`user` または `project`） |

#### 1.11.7 synapse skills add

リポジトリからスキルをインストールします（互換ラッパー; 新規インストールでは `gh skill install <repo> <skill>` を推奨）。

```bash
synapse skills add <repo>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `repo` | Yes | リポジトリ（例: `s-hiraoku/synapse-a2a`） |

**動作**: 内部で `npx skills add <repo> -g -a claude-code -y` を実行し、新規スキルを自動的に `~/.synapse/skills/` にインポートします。新しい入口として `gh skill install s-hiraoku/synapse-a2a <skill>` を推奨します（詳細は [`docs/skills-management.md`](../docs/skills-management.md)）。

#### 1.11.8 synapse skills create

新しいスキルのテンプレートを中央ストア（`~/.synapse/skills/`）に作成します。引数なしで実行すると、スキル名の入力を求められます。

```bash
synapse skills create [name]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | No | 作成するスキル名 |

> **Note:** `synapse skills` (TUI) の "Create Skill" オプションを選択すると、`anthropic-skill-creator` を使用した対話的なスキル作成のガイダンスが表示されます。

#### 1.11.9 synapse skills set list

登録済みスキルセット一覧を表示します。

```bash
synapse skills set list
```

#### 1.11.10 synapse skills set show

スキルセットの詳細を表示します。

```bash
synapse skills set show <name>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | スキルセット名 |

> **Note:** スキルセットを選択してエージェントを起動すると、スキルセットの詳細（名前・説明・含まれるスキル一覧）が初期インストラクションに自動的に含まれます。これによりエージェントは自分に割り当てられたスキルセットの目的と利用可能なスキルを認識できます。

#### 1.11.11 synapse skills apply

稼働中のエージェントにスキルセットを適用します。スキルファイルをエージェントのスキルディレクトリにコピーし、レジストリの `skill_set` フィールドを更新し、スキルセット情報を A2A 経由でエージェントに送信します。

```bash
synapse skills apply <target> <set_name> [--dry-run]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `target` | Yes | 対象エージェント（名前、ID、タイプ等） |
| `set_name` | Yes | 適用するスキルセット名 |
| `--dry-run` | No | 変更をプレビューするのみ（実際には適用しない） |

**例**:

```bash
synapse skills apply my-claude manager
synapse skills apply gemini-8110 developer --dry-run
```

---

### 1.12 synapse config

インタラクティブな TUI で設定を編集します。

```bash
synapse config [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | 編集するスコープ（`user` または `project`）。省略時はプロンプトで選択 |

**例**:

```bash
synapse config                  # インタラクティブモード（スコープを選択）
synapse config --scope user     # ユーザー設定を直接編集
synapse config --scope project  # プロジェクト設定を直接編集
```

**対話フロー**:

```
? Which settings file do you want to edit?
  ❯ User settings (~/.synapse/settings.json)
    Project settings (./.synapse/settings.json)
    Cancel

? Select a category to configure:
  ❯ Environment Variables - Configure SYNAPSE_* environment variables
    Instructions - Configure agent-specific instruction files
    A2A Protocol - Configure inter-agent communication settings
    Resume Flags - Configure CLI flags that indicate resume mode
    Save and exit
    Exit without saving
```

**カテゴリ**:

| カテゴリ | 編集対象 |
|----------|----------|
| Environment Variables | `env.SYNAPSE_*` 環境変数 |
| Instructions | `instructions.{default,claude,gemini,codex,opencode}` |
| Approval Mode | `approvalMode` (required/auto) |
| A2A Protocol | `a2a.flow` (auto/roundtrip/oneway) |
| Resume Flags | `resume_flags.{claude,codex,gemini,opencode,copilot}` |

---

### 1.13 synapse config show

現在の設定を表示します（読み取り専用）。

```bash
synapse config show [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | 表示するスコープ（`user`, `project`, または `merged`）。省略時は `merged` |

**例**:

```bash
synapse config show                  # マージ済み設定を表示（デフォルト）
synapse config show --scope user     # ユーザー設定のみ表示
synapse config show --scope project  # プロジェクト設定のみ表示
```

**出力例**:

```
Current settings (merged from all scopes):
------------------------------------------------------------
{
  "env": {
    "SYNAPSE_HISTORY_ENABLED": "true",
    "SYNAPSE_FILE_SAFETY_ENABLED": "true",
    ...
  },
  "instructions": {
    "default": "[SYNAPSE INSTRUCTIONS...]",
    ...
  },
  "approvalMode": "required",
  "a2a": { "flow": "auto" },
  "resume_flags": { ... }
}
```

---

### 1.14 synapse kill

実行中のエージェントをグレースフルシャットダウンします。

```bash
synapse kill <TARGET> [--force] [--no-merge]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `TARGET` | Yes | エージェント名、ID（`synapse-claude-8100`）、type-port（`claude-8100`）、またはタイプ |
| `--force`, `-f` | No | 確認なしで即時終了（SIGKILL） |
| `--no-merge` | No | worktree ブランチの自動マージをスキップ（ブランチを保持） |

**ターゲット解決の優先順位**:
1. カスタム名（`my-claude`）— 最優先
2. フルランタイムID（`synapse-claude-8100`）
3. type-port 省略形（`claude-8100`）
4. エージェントタイプ（`claude`）— 単一インスタンスの場合のみ

**グレースフルシャットダウンフロー**（`--force` なしの場合）:
1. HTTP シャットダウンリクエスト送信（最大10秒）
2. 猶予期間（残り時間の1/3、最低1秒）
3. SIGTERM 送信
4. エスカレーション待機（残りの時間）
5. プロセスが残っている場合 SIGKILL

デフォルトタイムアウトは30秒（`settings.json` の `shutdown.timeout_seconds` で変更可能）。

**例**:

```bash
synapse kill my-claude                  # カスタム名で指定
synapse kill synapse-claude-8100        # フルIDで指定
synapse kill claude-8100                # type-port で指定
synapse kill claude                     # タイプで指定（単一インスタンスの場合）
synapse kill claude -f                  # 確認なし即時終了
synapse kill claude --no-merge          # worktree 自動マージをスキップ
```

> **Worktree 自動マージ**: worktree で起動したエージェントを kill すると、デフォルトでブランチが親ブランチに自動マージされます（未コミットの変更は WIP コミットされます）。コンフリクト発生時はブランチが保持され警告が表示されます。`--no-merge` で自動マージをスキップできます。エージェントを停止せずにマージしたい場合は `synapse merge` を使用してください。

---

### 1.14.1 synapse merge

エージェントを停止せずに worktree ブランチを現在のブランチにマージします。

```bash
synapse merge <TARGET> [--dry-run] [--resolve-with <AGENT>]
synapse merge --all [--dry-run]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `TARGET` | Yes（`--all` 未指定時） | マージ対象のエージェント名、ID、またはタイプ |
| `--all` | No | すべての worktree エージェントのブランチをマージ |
| `--dry-run` | No | 実際にマージせずにプレビュー表示 |
| `--resolve-with <AGENT>` | No | コンフリクト発生時に指定エージェントに解消を委任（Phase 2）。`--all` とは併用不可 |

**`synapse kill --no-merge` + `synapse merge` の使い分け**:
- `synapse kill`: エージェントを停止し、デフォルトでブランチを自動マージ
- `synapse merge`: エージェントを**停止せずに**ブランチをマージ（作業を続行しながら中間成果を統合）

**例**:

```bash
synapse merge my-claude                    # エージェントのブランチをマージ
synapse merge --all                        # 全 worktree ブランチをマージ
synapse merge my-claude --dry-run          # マージのプレビュー
synapse merge my-claude --resolve-with gemini  # コンフリクト解消を Gemini に委任
```

---

### 1.14.2 synapse cleanup

親が消失した子エージェント（オーファン）を検出して終了します。`synapse spawn` は親の `SYNAPSE_AGENT_ID` を子に `SYNAPSE_SPAWNED_BY` として伝搬し、レジストリに親子関係を記録します。`synapse cleanup` はその関係を元に、親エントリがレジストリから消えている・親 PID が死亡している子をオーファンと判定します。

```bash
synapse cleanup [AGENT] [--dry-run] [--force]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `AGENT` | No | 対象オーファンのエージェント ID / 名前（省略時はすべてのオーファン） |
| `--dry-run` | No | 実際には終了せず、オーファン一覧のみ表示 |
| `--force`, `-f` | No | 確認プロンプトをスキップ |

**動作**:

1. `AgentRegistry.get_orphans()` でオーファン候補を列挙
2. `--dry-run` なら一覧を表示して終了
3. そうでなければ各オーファンに対して `synapse kill` 相当の終了処理を実行し、レジストリから登録解除
4. `AGENT` を指定した場合、そのエージェントがオーファンでなければ拒否（通常終了は `synapse kill` を使用）

**例**:

```bash
synapse cleanup --dry-run                  # オーファン一覧をプレビュー
synapse cleanup                            # 全オーファンを終了（確認あり）
synapse cleanup -f                         # 確認なしで全オーファンを終了
synapse cleanup stale-codex                # 特定のオーファンのみ終了
```

**`synapse kill` との使い分け**:
- `synapse kill <agent>`: 通常のグレースフルシャットダウン（親が生存している正常なエージェント向け）
- `synapse cleanup <agent>`: 親が消失したオーファン専用（非オーファンには適用されない）

**`SYNAPSE_ORPHAN_IDLE_TIMEOUT` 環境変数**: 秒数を設定すると、`synapse list` 実行時に長時間 READY 状態のオーファンを自動回収します。デフォルトは無効（未設定）で、`synapse cleanup` は明示的なオプトインとして残ります。

---

### 1.15 synapse jump

実行中のエージェントのターミナルウィンドウにジャンプします。

```bash
synapse jump <TARGET>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `TARGET` | Yes | エージェント名、ID、type-port、またはタイプ |

**対応ターミナル**: iTerm2, Terminal.app, Ghostty, VS Code, tmux, Zellij

> **Ghostty の制約**: Ghostty は AppleScript を使用して現在フォーカスされているウィンドウやタブを対象にします。`spawn` や `team start` の実行中にタブを切り替えると、意図しないタブにエージェントがスポーンされる可能性があるため、完了まで操作を控えてください。

**例**:

```bash
synapse jump my-claude                  # カスタム名で指定
synapse jump synapse-claude-8100        # フルIDで指定
synapse jump claude                     # タイプで指定（単一インスタンスの場合）
```

---

### 1.15.1 synapse send-keys

実行中エージェントの PTY に生バイトを書き込みます。`synapse jump` で人間がターミナルに入って手動でキー入力するのではなく、CLI / スクリプトからプログラム的に同じことをやる escape hatch です（[#695](https://github.com/s-hiraoku/synapse-a2a/issues/695)、Refs [#694](https://github.com/s-hiraoku/synapse-a2a/issues/694)）。

主なユースケース: codex CLI の編集確認ダイアログ、モデル選択ピッカー、レート制限ダイアログなど、親エージェントが通常の A2A メッセージでは答えられない TUI ダイアログでスタックしたエージェントの解除。

```bash
synapse send-keys <TARGET> [DATA] [--enter] [--no-escape] [--json]
```

| 引数 / フラグ | 必須 | 説明 |
|------|------|------|
| `TARGET` | Yes | エージェント名、ID、type-port、またはタイプ |
| `DATA` | No | 書き込むバイト列（例: `'a'`, `'y\r'`, `'\x1b'`）。`--enter` を指定する場合は省略可 |
| `--enter` | No | 末尾に CR (`\r`) を submit シーケンスとして付加 |
| `--no-escape` | No | `DATA` を `unicode_escape` でデコードせず literal として扱う（デフォルトは `\r` / `\x1b` 等を解釈） |
| `--json` | No | HTTP レスポンスを JSON で出力（`{ok, bytes_written, submit_seq_sent}`） |

**例**:

```bash
synapse send-keys codex 'y' --enter             # 編集確認ダイアログで Yes
synapse send-keys codex '\x1b'                  # ESC でモデルピッカーを閉じる
synapse send-keys claude '' --enter             # Enter のみを送信
synapse send-keys codex 'literal\r' --no-escape # \r をそのまま literal バイトとして送る
```

内部的には `POST /pty/write`（[2.3.3](#233-post-ptywrite)）を呼び出します。エンドポイントは `require_auth` で保護されており、`/tasks/{id}/cancel` や `/tasks/{id}/permission/approve` と同じトラストモデルです。

---

### 1.16 synapse rename

実行中のエージェントにカスタム名やロールを設定します。

```bash
synapse rename <TARGET> [--name NAME] [--role ROLE] [--clear]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `TARGET` | Yes | エージェント名、ID、type-port、またはタイプ |
| `--name`, `-n` | No | カスタム名 |
| `--role`, `-r` | No | ロール（役割の説明。`@path` でファイルから読み込み可） |
| `--clear`, `-c` | No | 名前とロールをクリア |

**例**:

```bash
synapse rename synapse-claude-8100 --name my-claude
synapse rename my-claude --role "コードレビュー担当"
synapse rename claude --name reviewer --role "全PRをレビュー"
synapse rename my-claude --clear                          # 名前・ロールをクリア
```

---

### 1.17 synapse init

Synapse 設定を初期化します（`.synapse/settings.json` の作成とスキルのコピー）。

```bash
synapse init [--scope SCOPE]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | `user`（`~/.synapse`）または `project`（`./.synapse`）。省略時はインタラクティブ選択 |

**例**:

```bash
synapse init                    # インタラクティブにスコープ選択
synapse init --scope user       # ユーザースコープに作成
synapse init --scope project    # プロジェクトスコープに作成
```

---

### 1.18 synapse reset

設定をデフォルト値にリセットし、スキルを再インストールします。

```bash
synapse reset [--scope SCOPE] [--force]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | `user`、`project`、または `both`。省略時はインタラクティブ選択 |
| `--force`, `-f` | No | 確認プロンプトをスキップ |

**例**:

```bash
synapse reset                        # インタラクティブにスコープ選択
synapse reset --scope user           # ユーザー設定をリセット
synapse reset --scope project        # プロジェクト設定をリセット
synapse reset --scope both -f        # 両方を確認なしでリセット
```

---

### 1.19 synapse auth

API キー認証の管理コマンドです。`SYNAPSE_AUTH_ENABLED=true` で認証を有効化します。

#### synapse auth setup

API キーを生成し、セットアップ手順を表示します。

```bash
synapse auth setup
```

2つのキー（API キーと管理キー）を生成し、環境変数の設定例を表示します。

#### synapse auth generate-key

API キーを生成します。

```bash
synapse auth generate-key [--count N] [--export]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--count`, `-n` | No | 生成するキーの数（デフォルト: 1） |
| `--export`, `-e` | No | `export SYNAPSE_API_KEYS=...` 形式で出力 |

**例**:

```bash
synapse auth setup                   # セットアップガイドを表示
synapse auth generate-key            # キーを1つ生成
synapse auth generate-key -n 3 -e    # 3つのキーをexport形式で生成
```

---

### 1.20 synapse memory

エージェント間の共有メモリ（知識ベース）を管理します。

```bash
synapse memory <subcommand>
```

#### 1.21.1 synapse memory save

メモリを保存します（key が既存の場合は UPSERT）。

```bash
synapse memory save <key> <content> [--tags TAG1,TAG2] [--notify]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `key` | Yes | メモリの一意キー（例: `auth-pattern`） |
| `content` | Yes | メモリ本文 |
| `--tags` | No | タグ（カンマ区切り、例: `architecture,auth`） |
| `--notify` | No | 保存後に `synapse broadcast` で他エージェントに通知 |

#### 1.21.2 synapse memory list

メモリ一覧を表示します。

```bash
synapse memory list [--author AUTHOR] [--tags TAGS] [--limit N]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--author` | No | 著者（agent_id）で絞り込み |
| `--tags` | No | タグで絞り込み（カンマ区切り） |
| `--limit` | No | 表示件数上限（デフォルト: 50） |

#### 1.21.3 synapse memory show

メモリの詳細を表示します。

```bash
synapse memory show <id_or_key>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `id_or_key` | Yes | メモリの UUID またはキー |

#### 1.21.4 synapse memory search

メモリを検索します（key, content, tags を横断検索）。

```bash
synapse memory search <query>
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `query` | Yes | 検索クエリ（LIKE マッチング、結果は最大100件） |

#### 1.21.5 synapse memory delete

メモリを削除します。

```bash
synapse memory delete <id_or_key> [--force]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `id_or_key` | Yes | メモリの UUID またはキー |
| `--force` | No | 確認なしで削除 |

#### 1.21.6 synapse memory stats

メモリの統計情報を表示します（件数、著者別、タグ別）。

```bash
synapse memory stats
```

---

### 1.21 synapse wiki

LLM Wiki（知識蓄積レイヤー）を管理します。エージェントが段階的にナレッジベースを構築・維持するための CLI コマンド群です。Wiki ディレクトリは初回アクセス時に自動作成されます。

```bash
synapse wiki <subcommand>
```

**ストレージ**:

| スコープ | パス |
|---------|------|
| Project（デフォルト） | `.synapse/wiki/` |
| Global | `~/.synapse/wiki/` |

**設定**: `wiki.enabled` in `.synapse/settings.json`（デフォルト: `true`）

#### 1.21.1 synapse wiki ingest

ソースファイルを Wiki に取り込みます。`sources/` にファイルをコピーし、`log.md` に記録を追記します。エージェントが起動中の場合、要約ページの作成や関連ページの更新が行われます。

```bash
synapse wiki ingest <source-path> [--scope project|global]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `source-path` | Yes | 取り込むソースファイルのパス |
| `--scope` | No | スコープ（`project`（デフォルト）または `global`） |

#### 1.21.2 synapse wiki query

Wiki に質問します。`index.md` をパースして関連ページ候補を返します。エージェントが起動中の場合、関連ページを読んで回答を合成します。

```bash
synapse wiki query "<question>" [--scope project|global]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `question` | Yes | 質問テキスト |
| `--scope` | No | スコープ（`project`（デフォルト）または `global`） |

#### 1.21.3 synapse wiki lint

Wiki の整合性チェックを実行します。frontmatter 検証、孤立リンク検出、orphan ページ列挙を行います。

```bash
synapse wiki lint [--scope project|global]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | スコープ（`project`（デフォルト）または `global`） |

#### 1.21.4 synapse wiki status

Wiki の状態を表示します（ページ数、ソース数、最終更新日時、健康度スコア）。

```bash
synapse wiki status [--scope project|global]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--scope` | No | スコープ（`project`（デフォルト）または `global`） |

---

### 1.22 synapse session

チーム構成のスナップショットを保存・復元します。実行中のエージェント構成を名前付きで保存し、後から同じ構成を再現できます。

**ストレージ**:

| スコープ | パス |
|---------|------|
| Project（デフォルト） | `.synapse/sessions/<name>.json` |
| User | `~/.synapse/sessions/<name>.json` |

#### 1.22.1 synapse session save

実行中のエージェントをセッションとして保存します。各エージェントの `session_id` もレジストリから取得して保存されます（`--resume` 復元に使用）。

```bash
synapse session save <name> [--project|--user|--workdir <dir>]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | セッション名（英数字、ドット、ハイフン、アンダースコア） |
| `--project` | No | プロジェクトスコープに保存（デフォルト） |
| `--user` | No | ユーザースコープに保存（全エージェントを対象） |
| `--workdir <dir>` | No | 指定ディレクトリを project スコープとして使用（`<dir>/.synapse/sessions/`） |

**例**:

```bash
synapse session save my-team                    # CWDのエージェントを保存
synapse session save my-team --user             # ユーザースコープに保存
synapse session save my-team --workdir /tmp/p   # /tmp/p の project スコープに保存
```

#### 1.22.2 synapse session list

保存済みセッションを一覧表示します。

```bash
synapse session list [--project|--user|--workdir <dir>]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--project` | No | プロジェクトスコープのみ表示（デフォルト） |
| `--user` | No | ユーザースコープのみ表示 |
| `--workdir DIR` | No | 指定ディレクトリの `DIR/.synapse/sessions/` を使用 |

#### 1.22.3 synapse session show

セッションの詳細（エージェント構成）を表示します。各エージェントの `session_id` も表示されます（保存時に取得された場合）。

```bash
synapse session show <name> [--project|--user|--workdir <dir>]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | セッション名 |
| `--project` | No | プロジェクトスコープ（デフォルト） |
| `--user` | No | ユーザースコープ |
| `--workdir DIR` | No | 指定ディレクトリの `DIR/.synapse/sessions/` を使用 |

#### 1.22.4 synapse session restore

保存済みセッションを復元し、全エージェントを spawn します。

```bash
synapse session restore <name> [--project|--user|--workdir <dir>] [--worktree] [--resume] [-- tool_args...]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | セッション名 |
| `--project` | No | プロジェクトスコープ（デフォルト） |
| `--user` | No | ユーザースコープ |
| `--workdir DIR` | No | 指定ディレクトリの `DIR/.synapse/sessions/` を使用 |
| `--worktree` | No | worktree 分離を強制（保存時の設定を上書き） |
| `--resume` | No | 各エージェントの CLI 会話セッションを再開（保存時の `session_id` を使用） |
| `-- tool_args` | No | ツール固有の引数（全エージェントに適用） |

**例**:

```bash
synapse session restore my-team                              # 通常復元
synapse session restore my-team --worktree                   # worktree で復元
synapse session restore my-team --resume                     # 会話セッションを再開して復元
synapse session restore my-team --worktree --resume          # worktree + resume
synapse session restore my-team -- --dangerously-skip-permissions  # ツール引数付き
```

**`--resume` の詳細**:

`session save` 時にレジストリから取得した `session_id` を使い、各エージェントの CLI 固有の resume 引数を自動生成します。

| エージェント | session_id あり | session_id なし |
|-------------|----------------|----------------|
| claude | `--resume <id>` | `--continue` |
| gemini | `--resume <id>` | `--resume` |
| codex | `resume <id>` | `resume --last` |
| copilot | `--resume` | `--resume` |
| opencode | （未対応） | （未対応） |

resume に失敗した場合（プロセスが10秒以内に終了）、resume 引数なしで自動リトライします（shell レベルの time guard による fallback）。

#### 1.22.5 synapse session delete

保存済みセッションを削除します。

```bash
synapse session delete <name> [--project|--user|--workdir <dir>] [--force]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `name` | Yes | セッション名 |
| `--project` | No | プロジェクトスコープ（デフォルト） |
| `--user` | No | ユーザースコープ |
| `--workdir DIR` | No | 指定ディレクトリの `DIR/.synapse/sessions/` を使用 |
| `--force` | No | 確認なしで削除 |

---

### 1.23 MCP ツール

MCP サーバー (`synapse mcp serve` / `python -m synapse.mcp`) が提供するツール一覧です。JSON-RPC `tools/call` で呼び出します。

#### bootstrap_agent

エージェントのランタイムコンテキスト（agent_id、ポート、利用可能な機能）を返します。

#### list_agents

実行中のすべての Synapse エージェントをステータスと接続情報付きで一覧表示します。

```json
// リクエスト (tools/call)
{
  "name": "list_agents",
  "arguments": {
    "status": "READY"
  }
}
```

| 引数 | 型 | 必須 | 説明 |
|------|------|------|------|
| `status` | string | No | ステータスでフィルタ（READY, PROCESSING, WAITING, DONE など） |

**レスポンス:**

```json
{
  "agents": [
    {
      "agent_id": "synapse-claude-8100",
      "agent_type": "claude",
      "name": "my-claude",
      "role": "code reviewer",
      "skill_set": null,
      "port": 8100,
      "status": "READY",
      "pid": 12345,
      "working_dir": "/path/to/project",
      "endpoint": "http://localhost:8100",
      "transport": "http",
      "current_task_preview": null,
      "task_received_at": null
    }
  ]
}
```

> **Tip**: `list_agents` は `synapse list --json` の MCP 版です。シェルコマンドを実行する代わりに、MCP プロトコル経由でエージェントレジストリを直接クエリできます。

#### analyze_task

ユーザーのプロンプトを解析し、チーム/タスク分割が有効な場合に提案を生成します（Smart Suggest）。レスポンスには `delegation_strategy`（`self` / `subagent` / `spawn`）と `recommended_worktree`（spawn 戦略またはファイル競合が多い場合に `true`）を含みます。

```json
// リクエスト (tools/call)
{
  "name": "analyze_task",
  "arguments": {
    "prompt": "このプロジェクトの認証をOAuth2に移行して"
  }
}
```

| 引数 | 型 | 必須 | 説明 |
|------|------|------|------|
| `prompt` | string | Yes | ユーザーの指示内容 |

**レスポンス（提案あり）:**

```json
{
  "suggestion": {
    "type": "team_split",
    "summary": "この作業は設計・実装・テストに分割すると効率的です",
    "tasks": [...],
    "canvas_plan_card_id": "plan-oauth2-migration",
    "approve_command": "synapse approve plan-oauth2-migration"
  },
  "triggered_by": ["keyword:移行", "multi_directory"]
}
```

**レスポンス（提案なし）:**

```json
{
  "suggestion": null,
  "reason": "no_trigger_matched"
}
```

トリガー条件は `.synapse/suggest.yaml` で設定可能です。提案が生成されると Canvas に Plan Card が自動投稿されます。

> **参考**: [Smart Suggest & Plan Canvas 設計](docs/design/smart-suggest-plan-canvas.md)

---

### 1.24 synapse canvas

エージェント共有のビジュアル出力面（Canvas）を管理します。ブラウザ UI で各種コンテンツをレンダリングします。

```bash
synapse canvas <subcommand>
```

#### 1.24.1 synapse canvas serve

Canvas サーバーを起動します（デフォルトでブラウザが自動オープン）。

```bash
synapse canvas serve [--port PORT] [--no-open]
```

| 引数 | 必須 | 説明 |
|------|------|------|
| `--port` | No | サーバーポート（デフォルト: 3000） |
| `--no-open` | No | ブラウザの自動オープンを抑制 |

#### 1.24.2 synapse canvas status / stop / restart

```bash
synapse canvas status [--port PORT]              # Canvas サーバーのステータス表示
synapse canvas stop [--port PORT]                # Canvas サーバーを停止
synapse canvas restart [--port PORT] [--no-open] # 同じポートで停止 → 再起動
```

`restart` は Canvas が起動時に HTML/JS アセットをキャッシュするため、アセット更新後にワンショットでリフレッシュする用途に使います。`--no-open` でブラウザ自動オープンを抑制できます。

> **Tip**: サイドバー `Harnesses → Skills` (`#/harnesses/skills`) から、全スコープで検出されたスキルを **2 段階の階層**（大分類 → 中分類 → スキル）で閲覧できます。大分類は **User Global / Projects / Synapse Central Store** の 3 セクション（上から順）、中分類は:
>
> - **User Global** の中は `agent_dirs` 由来のエージェントバケット — **Claude Code** (`.claude/skills/**`) と **Codex / OpenCode / Gemini / Copilot**（共有 `.agents/skills/**`）。
> - **Projects** の中はアクティブなエージェントの `working_dir` から検出したプロジェクトルート（worktree は base リポに正規化）。各プロジェクト内でさらに `.claude` / `.agents` のサブグループに分かれます（ひとつのバケットしかないプロジェクトは内側ヘッダ省略）。
>
> 列は NAME / DESCRIPTION / LOCATION、LOCATION はターゲット（`agent_dirs`）のバッジと絶対パスの 2 段表示です。グループ行は折りたたみ可能で、名前フィルタに応じて空グループは自動的に隠れます。アセットキャッシュ更新後に表示が古い場合は `synapse canvas restart` を実行してください（`synapse canvas status` で `⚠ STALE` が出ている場合のリフレッシュ手段）。
>
> **Tip**: 同じ `Harnesses` 配下に `MCP Servers` (`#/harnesses/mcp`) もあり、複数のエージェント設定ファイルから検出された MCP サーバーを同じ **2 段階の階層**で表示します:
>
> - **User Global**（上）は **エージェント別** に分かれた中分類: Claude Code (`~/.claude.json`) / Codex (`~/.codex/config.toml`、TOML) / Gemini (`~/.gemini/settings.json`) / OpenCode (`~/.config/opencode/opencode.json`) / Claude Desktop (`~/Library/Application Support/Claude/claude_desktop_config.json`)。
> - **Projects**（下）は **プロジェクトディレクトリ別** の中分類。`.mcp.json` がないプロジェクトは点線フォルダアイコンと `no .mcp.json` バッジ付きの行として表示され、「MCP 未設定」と「スキャン対象外」を区別できます。
>
> 列は NAME / COMMAND / DETAILS、DETAILS には transport `type` と `env:KEY` バッジ（キーのみ、値はブラウザに送られません）および `source_file` のパスが並びます。

#### 1.24.3 コンテンツ投稿コマンド

各フォーマットに対応したショートカットコマンドです。

| コマンド | 説明 |
|---------|------|
| `synapse canvas mermaid <body>` | Mermaid ダイアグラムカード |
| `synapse canvas markdown <body>` | Markdown カード |
| `synapse canvas table <json>` | テーブルカード |
| `synapse canvas chart <json>` | Chart.js カード |
| `synapse canvas code <body>` | シンタックスハイライト付きコードカード |
| `synapse canvas html <body>` | 生 HTML カード（サンドボックス iframe） |
| `synapse canvas post artifact <body>` | インタラクティブ HTML/JS/CSS アプリカード（サンドボックス iframe） |
| `synapse canvas diff <body>` | サイドバイサイド diff カード |
| `synapse canvas image <url>` | 画像カード |
| `synapse canvas briefing <json>` | ブリーフィングテンプレートカード。`--file` 対応 |
| `synapse canvas plan <json>` | **Plan Card** テンプレート（Mermaid DAG + ステップリスト）。`--file` 対応 |
| `synapse canvas post-raw <json>` | 生 Canvas Message Protocol JSON |
| `synapse canvas post progress <json>` | プログレスバーカード |
| `synapse canvas post terminal <string>` | ターミナル出力カード（ANSI エスケープ対応） |
| `synapse canvas post dependency-graph <json>` | 依存関係グラフカード |
| `synapse canvas post cost <json>` | トークン/コスト集計テーブル |

#### 1.24.4 synapse canvas plan

Plan Card テンプレートを投稿します。Mermaid DAG とステップリストで計画を可視化します。

```bash
synapse canvas plan '<json>' [--file FILE]
```

**データ構造例**:

```json
{
  "title": "OAuth2 移行計画",
  "plan_id": "plan-oauth2-migration",
  "status": "proposed",
  "mermaid": "graph TD\n  A[設計] --> B[実装]\n  B --> C[テスト]",
  "steps": [
    {
      "id": "task-001",
      "subject": "OAuth2 設計",
      "agent": "claude",
      "status": "pending",
      "blocked_by": []
    }
  ],
  "actions": ["approve", "edit", "cancel"]
}
```

**Plan Card ステータス**:

| status | 意味 |
|--------|------|
| `proposed` | 提案中（承認待ち） |
| `active` | 承認済み・実行中 |
| `completed` | 全タスク完了 |
| `cancelled` | キャンセル済み |

#### 1.24.5 カードダウンロード

Canvas カードをファイルとしてダウンロードします。UI のカードグリッドヘッダーおよび Spotlight タイトルバーにダウンロードボタンが表示されます。

**API エンドポイント**:

```
GET /api/cards/{card_id}/download?format={format}
```

| パラメータ | 必須 | 説明 |
|-----------|------|------|
| `card_id` | Yes | ダウンロード対象のカード ID |
| `format` | No | 出力形式（`md`, `json`, `csv`, `html`, `native`, `txt`）。省略時はフォーマットに応じた最適な形式 |

**フォーマット → ダウンロード形式マッピング**:

| グループ | 対象フォーマット | デフォルト出力 |
|---------|-----------------|---------------|
| Markdown | markdown, checklist, tip, alert, status, metric, progress, timeline, link-preview | `.md` |
| Native | code, html, artifact, diff, mermaid, terminal, image | 元形式（`.py`, `.html`, `.diff`, `.mmd`, `.txt`, `.png` 等） |
| JSON | json, chart, dependency-graph, trace, log, file-preview, plan | `.json` |
| CSV | table, cost | `.csv` |

※ `format=plan` は JSON (.json) として出力。`template=plan` のカードはデフォルトで Markdown (.md) として出力される。

テンプレートカード（briefing, comparison, dashboard, steps, slides, plan）はデフォルトで Markdown、`?format=json` で JSON としてエクスポートされます。

#### 1.24.6 synapse canvas list / delete / clear

```bash
synapse canvas list [--mine] [--search TERM] [--type TYPE]   # カード一覧
synapse canvas delete <card_id>                               # カード削除
synapse canvas clear [--agent AGENT]                          # 全カードクリア
```

### 1.25 synapse multiagent (synapse map)

宣言的なマルチエージェント協調パターンの管理と実行を行います。Workflow（命令的なステップ列）とは異なり、エージェントの振る舞いルールを定義します。

> コンセプト・YAML スキーマ・5 パターンの使い分け・拡張手順の詳細は
> [`multi-agent-patterns.md`](multi-agent-patterns.md) を参照してください。
> 実用サンプルは [`examples/patterns/`](../examples/patterns/) にあります。

```bash
synapse multiagent <subcommand>
synapse map <subcommand>               # エイリアス
```

#### 1.25.1 synapse multiagent init

新しいパターンテンプレート YAML を作成します。

```bash
synapse multiagent init <pattern_type> [--name NAME] [--user] [--force]
```

| パラメータ | 必須 | 説明 |
|-----------|------|------|
| `pattern_type` | Yes | パターンタイプ: `generator-verifier`, `orchestrator-subagent`, `agent-teams`, `message-bus`, `shared-state` |
| `--name NAME` | No | パターン名（デフォルト: pattern_type と同名） |
| `--user` | No | ユーザースコープに保存（`~/.synapse/patterns/`） |
| `--force` | No | 既存パターンを上書き |

**パターンタイプ:**

| タイプ | 説明 |
|-------|------|
| `generator-verifier` | 出力を生成し、基準に対して検証（最大反復回数指定可能） |
| `orchestrator-subagent` | タスクを分解してサブエージェントに委任（並列実行可能） |
| `agent-teams` | タスクキューを並列ワーカーで処理 |
| `message-bus` | pub/sub によるイベント駆動型エージェント協調 |
| `shared-state` | 共有 Wiki を通じたエージェント協調 |

#### 1.25.2 synapse multiagent list

```bash
synapse multiagent list [--user] [--project]
```

保存済みパターンの一覧を表示します。`--user` / `--project` でスコープをフィルタできます。

#### 1.25.3 synapse multiagent show

```bash
synapse multiagent show <pattern_name> [--user] [--project]
```

パターンの YAML 定義を表示します。

#### 1.25.4 synapse multiagent run

```bash
synapse multiagent run <pattern_name> --task <task> [--dry-run] [--async] [--user] [--project]
```

| パラメータ | 必須 | 説明 |
|-----------|------|------|
| `pattern_name` | Yes | 実行するパターン名 |
| `--task <task>`, `-t <task>` | Yes | タスクメッセージ |
| `--dry-run` | No | プレビューのみ（実行しない） |
| `--async` | No | バックグラウンド実行（`run_id` を返す） |

#### 1.25.5 synapse multiagent status / stop

```bash
synapse multiagent status <run_id>    # 実行状態を表示
synapse multiagent stop <run_id>      # 実行中のパターンを停止
```

#### Canvas 統合

Canvas UI の Patterns タブでパターンの一覧と詳細を表示できます。

| エンドポイント | 説明 |
|-------------|------|
| `GET /api/multiagent` | パターン一覧 |
| `GET /api/multiagent/runs` | 実行中・最近の実行一覧 |
| `GET /api/multiagent/runs/{run_id}` | 特定の実行状態 |
| `GET /api/multiagent/{name}` | パターン定義の詳細 |

---

### 1.26 synapse waiting-debug

Phase 1.5 の WAITING 観測データ収集パイプライン (v0.28.1 以降)。

```bash
# 登録済み全エージェントから /debug/waiting snapshot を集めて JSONL に追記
synapse waiting-debug collect
# デフォルト: ~/.synapse/waiting_debug.jsonl
# --out <path>           出力先を変更
# --agent <agent_id>     特定エージェントに絞る
# --include-empty        attempts が空のエージェントも記録
# --timeout <seconds>    /debug/waiting へのHTTP timeout（default: 5.0）

# JSONL を集計（per-profile / pattern_source / path_used / confidence / idle_gate_drops / renderer_unavailable_agents）
synapse waiting-debug report
# --in <path>            入力先を変更（default: ~/.synapse/waiting_debug.jsonl）
# --since <iso>          指定時刻以降のレコードのみ
# --agent <agent_id>     特定エージェントのみ
# --json                 集計を JSON で出力（stdout）
# --out <path>           集計を JSON として指定ファイルに書き出し、stdout は空に保つ（cron / スクリプト向け）
```

- `collect` は各エージェントの `http://localhost:<port>/debug/waiting` を **5 秒 timeout**（`--timeout` で上書き可能、v0.28.2 で 3 秒 → 5 秒に引き上げ）で叩き、取得した snapshot に `agent_id` / `agent_type` / `port` / `collected_at` を付与して JSONL に追記します。取得に失敗したエージェントについては stderr に 1 件 warning を出して skip します（legacy な pre-0.28.0 バイナリで起動中のエージェントは `/debug/waiting` を公開していないので、この挙動が正常です）。`HOME` を上書きして走らせるテスト／代替プロファイルでもデフォルト出力先が期待通り `<HOME>/.synapse/waiting_debug.jsonl` に解決されます（v0.28.2 で遅延解決化）。
- `report` は集計のみで副作用はありません。`idle_gate_drops` は「regex にマッチしたが idle gate を通らなかった」件数、`renderer_unavailable_agents` は `snapshot.renderer_available == false` だったエージェントの数です。`--out` を指定すると stdout には何も出力せず、指定ファイルに JSON 集計を書き出します（cron / scripting 向け）。`--out` と `--json` を同時に指定した場合は `--out` 優先（stdout は空）です。
- `collected_at` が ISO-8601 としてパースできないレコードは、サイレント drop せず stderr に `Warning: record at line N has unparseable collected_at: 'value' (reason)` を 1 件出した上でその行をスキップします（v0.28.2）。JSONL が cron 出力と混ざった場合の早期検出に使えます。
- cron / launchd で定期的に collect を回すための運用手順（ProgramArguments の絶対パス、PATH 継承問題、バージョン bump の必要性、`--timeout` / `--out` の使い分け）は [`docs/phase15-collection.md`](../docs/phase15-collection.md) を参照。

---

### 1.27 synapse watchdog

スタックしたエージェントを heuristic で検知する one-shot コマンド (Stage 1 MVP, [#646](https://github.com/s-hiraoku/synapse-a2a/issues/646))。`synapse list` が「現在の STATUS」を表示するのに対し、`synapse watchdog check` は「その STATUS が想定より長く続いていないか」を判定して可視化します。

```bash
synapse watchdog check               # 全 live エージェントを table 形式でチェック（デフォルト）
synapse watchdog check --alarm-only  # alarm が立った行だけ表示
synapse watchdog check --json        # 各 report を JSON 配列で出力（programmatic consumer 向け）
```

**ヒューリスティック（優先順位順）**:

| # | 条件 | アラーム文言 |
|---|------|--------------|
| 1 | `RATE_LIMITED` が 30 分超 | `Rate-limited > 30m` |
| 2 | `SENDING_REPLY` が 60 秒超 | `Send stuck > 60s` |
| 3 | `WAITING` 中に PTY tail に codex CLI のレート制限ダイアログ（"Hide future rate limit reminders about switching models" / "Press enter to confirm ... esc to go back"）が残存 ([#691](https://github.com/s-hiraoku/synapse-a2a/issues/691) / [#692](https://github.com/s-hiraoku/synapse-a2a/pull/692)) | `rate_limit_dialog` |
| 4 | `WAITING` 中に PTY tail に codex CLI の編集確認ダイアログ（"Would you like to ..."）が残存 ([#707](https://github.com/s-hiraoku/synapse-a2a/pull/707)) | `edit_confirmation_dialog` |
| 5 | `PROCESSING` が 30 分超で、直近 10 分の outbound A2A 送信が 0 件 | `Stuck-on-reply suspected` |
| 6 | spawn から 60 秒〜5 分経過しても READY にならない | `Spawn never ready` |

ダイアログ系のアラームは `synapse send-keys <target> '\x1b'`（レート制限ダイアログを ESC で閉じる）または `synapse send-keys <target> 'y' --enter`（編集確認ダイアログを承認）で `synapse jump` せずに解除できます ([#695](https://github.com/s-hiraoku/synapse-a2a/issues/695))。`alarm_reason` フィールドにはダイアログ検知の根拠（"PTY tail contains codex CLI rate-limit reminder dialog" など）が入り、duration ベースの heuristic では `null` です。

**出力カラム**:

| 列 | 説明 |
|----|------|
| ID | エージェントID |
| STATUS | 現在のステータス（`READY`, `PROCESSING`, `RATE_LIMITED`, `SENDING_REPLY` など） |
| UPTIME | `registered_at` からの経過時間 |
| SAME_STATUS_FOR | `last_status_change_at` からの経過時間（同じ STATUS が継続している時間） |
| LAST_OUTBOUND | 直近の outbound A2A 送信からの経過時間（`(none)` は履歴なし） |
| ALARM | ヒューリスティックに該当した場合のメッセージ（該当なしは `-`） |

**JSON 出力**: 各 report は `agent_id` / `status` / `uptime_seconds` / `same_status_seconds` / `last_outbound_seconds_ago` / `alarm` / `alarm_reason` を持つオブジェクト配列です。`alarm` は該当ヒューリスティックなしの場合 `null`。`alarm_reason` はダイアログ検知系の alarm（`rate_limit_dialog` / `edit_confirmation_dialog`）でのみ詳細メッセージが入り、それ以外では `null`。

**後方互換**: `last_status_change_at` フィールドは本機能で導入されたもので、レジストリの実ステータス遷移時のみ書き込まれます（no-op rewrite では既存値を保持）。古いレジストリエントリ（フィールドが欠落）に対する duration ベースのヒューリスティックは silent に skip されます（false positive 防止）。

**Stage 2-4（future work）**: バックグラウンドデーモン、A2A push 通知、通知の cooldown、マルチ watchdog のロック、`synapse list --watch` 統合、自動 recovery は本 PR の scope 外で、それぞれ別 PR として段階的に追加予定です。

---

## 2. HTTP API リファレンス

### 2.1 エンドポイント一覧

```mermaid
flowchart LR
    Client["クライアント"]
    Server["FastAPI Server"]

    Client -->|"POST /tasks/send"| Server
    Client -->|"GET /status"| Server
    Client -->|"GET /.well-known/agent.json"| Server
    Client -->|"POST /tasks/send-priority"| Server
    Client -->|"/external/*"| Server
```

#### Google A2A 互換 API

| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/.well-known/agent.json` | Agent Card（エージェント情報） |
| POST | `/tasks/send` | Task ベースでメッセージ送信 |
| POST | `/tasks/create` | Task 作成のみ（PTY送信なし、--wait用） |
| POST | `/spawn` | エージェントを新しいペインで起動（Synapse 拡張）。`worktree: true` または `worktree: "name"` で worktree 分離。レスポンスに `worktree_path`, `worktree_branch` を含む |
| GET | `/tasks/{id}` | Task 状態取得 |
| GET | `/tasks` | Task 一覧 |
| POST | `/tasks/{id}/cancel` | Task キャンセル |
| POST | `/tasks/send-priority` | Priority 付きメッセージ送信（Synapse 拡張） |
| POST | `/history/update` | sender 側 history ステータスを best-effort で更新（完了コールバック、Synapse 拡張） |
| GET | `/reply-stack/list` | 返信可能な sender 一覧取得 |
| GET | `/reply-stack/get` | 返信先 sender 情報取得（`?sender_id=` で指定可） |
| GET | `/reply-stack/pop` | 返信先 sender 情報取得＋削除（`?sender_id=` で指定可） |

> **Readiness Gate**: `/tasks/send` と `/tasks/send-priority` は、エージェント初期化（Identity Instruction 送信）完了前は HTTP 503（`Retry-After: 5`）を返します。Priority 5 と返信メッセージ（`in_reply_to`）はバイパスします。

#### Agent Teams API

| メソッド | パス | 説明 |
|---------|------|------|
| POST | `/tasks/{id}/approve` | プラン承認 |
| POST | `/tasks/{id}/reject` | プラン却下（理由付き） |
| POST | `/team/start` | エージェントチームをターミナルペインで起動（A2A経由） |

#### Permission Detection API

| メソッド | パス | 説明 |
|---------|------|------|
| POST | `/tasks/{id}/permission/approve` | 権限プロンプトを承認（プロファイル固有の承認レスポンスをエージェント PTY に送信） |
| POST | `/tasks/{id}/permission/deny` | 権限プロンプトを拒否（プロファイルの `deny_response` をエージェント PTY に送信） |
| POST | `/pty/write` | 生バイトをエージェント PTY に書き込む escape hatch（[#695](https://github.com/s-hiraoku/synapse-a2a/issues/695)）。`require_auth` で保護され、`/tasks/{id}/cancel` / `permission/approve` と同じトラストモデル。詳細は [2.3.3](#233-post-ptywrite) |

> **ステータスマッピング**: エージェントが WAITING 状態に入ると、A2A タスクステータスは Google A2A 仕様に準拠して `input_required` にマッピングされます。子エージェントは従来の permission metadata に加え、親側 Approval Gate が処理できる `permission_escalation` ブロックを送信します。`synapse send --wait` は `input_required` を終端失敗とみなさず、親の介入で解消されるか `SYNAPSE_PARENT_INTERVENTION_TIMEOUT` に達するまで待機します。詳細は [docs/permission-detection-spec.md](../docs/permission-detection-spec.md) を参照。

#### Shared Memory API

| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/memory/list` | メモリ一覧取得（`?author=`, `?tags=`, `?limit=` で絞り込み） |
| POST | `/memory/save` | メモリ保存（UPSERT on key） |
| GET | `/memory/search` | メモリ検索（`?q=` で key/content/tags を横断検索、`?limit=` で件数制限、デフォルト100） |
| GET | `/memory/{id_or_key}` | メモリ詳細取得（ID またはキーで指定） |
| DELETE | `/memory/{id_or_key}` | メモリ削除 |

#### 外部エージェント管理 API

| メソッド | パス | 説明 |
|---------|------|------|
| POST | `/external/discover` | 外部エージェントを発見・登録 |
| GET | `/external/agents` | 登録済み外部エージェント一覧 |
| GET | `/external/agents/{alias}` | 外部エージェント詳細 |
| DELETE | `/external/agents/{alias}` | 外部エージェント削除 |
| POST | `/external/agents/{alias}/send` | 外部エージェントにメッセージ送信 |

---

### 2.2 POST /tasks/send

Task ベースでエージェントにメッセージを送信します。

**リクエスト**:

```http
POST /tasks/send HTTP/1.1
Host: localhost:8100
Content-Type: application/json

{
  "message": {
    "role": "user",
    "parts": [{"type": "text", "text": "メッセージ内容"}]
  }
}
```

| フィールド | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `message` | object | Yes | 送信するメッセージ |
| `message.role` | string | Yes | "user" |
| `message.parts` | array | Yes | メッセージパーツ |

**レスポンス**:

```json
{
  "task": {
    "id": "uuid-task-id",
    "status": "working",
    "artifacts": [],
    "created_at": "2025-01-15T10:00:00Z",
    "updated_at": "2025-01-15T10:00:00Z"
  }
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `task.id` | string | タスク ID |
| `task.status` | string | タスク状態 |

**エラーレスポンス**:

```json
{
  "detail": "Agent not running"
}
```

| ステータスコード | 説明 |
|----------------|------|
| 200 | 成功 |
| 500 | 書き込みエラー |
| 503 | エージェント未起動、または初期化中（Readiness Gate: `Retry-After: 5` ヘッダー付き） |

**curl 例**:

```bash
curl -X POST http://localhost:8100/tasks/send \
  -H "Content-Type: application/json" \
  -d '{"message": {"role": "user", "parts": [{"type": "text", "text": "Hello!"}]}}'
```

### 2.2.1 POST /tasks/send-priority

Priority 付きでメッセージを送信します（Synapse 拡張）。

**リクエスト**:

```http
POST /tasks/send-priority?priority=3 HTTP/1.1
Host: localhost:8100
Content-Type: application/json

{
  "message": {
    "role": "user",
    "parts": [{"type": "text", "text": "メッセージ内容"}]
  }
}
```

| パラメータ | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `priority` | int | No | 優先度（1-5、デフォルト: 3） |

**Priority の動作**:

| 値 | 動作 |
|----|------|
| 1-4 | 直接 stdin に書き込み |
| 5 | SIGINT 送信後に書き込み（Readiness Gate をバイパス） |

**curl 例**:

```bash
# 通常メッセージ
curl -X POST "http://localhost:8100/tasks/send-priority?priority=3" \
  -H "Content-Type: application/json" \
  -d '{"message": {"role": "user", "parts": [{"type": "text", "text": "Hello!"}]}}'

# 緊急停止
curl -X POST "http://localhost:8100/tasks/send-priority?priority=5" \
  -H "Content-Type: application/json" \
  -d '{"message": {"role": "user", "parts": [{"type": "text", "text": "処理を止めて"}]}}'
```

---

### 2.2.2 POST /history/update

`--silent` 送信時の完了コールバック用エンドポイントです（Synapse 拡張）。受信側エージェントがタスクを完了すると、sender 側の history ステータスを best-effort で更新します。

**リクエスト**:

```http
POST /history/update HTTP/1.1
Host: localhost:8100
Content-Type: application/json

{
  "task_id": "uuid-task-id",
  "status": "completed",
  "output_summary": "タスクの出力サマリー（省略可）"
}
```

| フィールド | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `task_id` | string | Yes | 更新対象のタスク ID |
| `status` | string | Yes | 新しいステータス（`completed` / `failed` / `canceled`） |
| `output_summary` | string | No | タスク出力のサマリー |

**レスポンス**:

```json
{
  "updated": true,
  "task_id": "uuid-task-id",
  "status": "completed"
}
```

**エラーレスポンス**:

| ステータスコード | 説明 |
|----------------|------|
| 200 | 更新成功 |
| 404 | 指定された task_id が history に存在しない |

**動作の流れ**:

1. sender が `synapse send --silent` でメッセージを送信
2. receiver がタスクを処理し、完了（`completed` / `failed` / `canceled`）に遷移
3. receiver が sender の `/history/update` に POST して、sender 側 history のステータスを更新
4. 通知不達時は sender 側 history は `sent` のまま（best-effort）

---

### 2.3 GET /status

エージェントの状態とコンテキストを取得します。認証が有効な場合は API キーが必要です（既定では localhost からのアクセスを除く）。

**リクエスト**:

```http
GET /status HTTP/1.1
Host: localhost:8100
```

**レスポンス**:

```json
{
  "status": "READY",
  "context": "最新の出力内容（最大2000文字）"
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `status` | string | 現在の状態 |
| `context` | string | 出力バッファの末尾 |

**status の値**:

| 値 | 説明 |
|----|------|
| `PROCESSING` | 処理中・起動中 |
| `READY` | 待機中（プロンプト表示） |
| `SENDING_REPLY` | outbound A2A send/reply POST 中（一時表示。完了後は直前のステータスへ戻る） |
| `NOT_STARTED` | 未起動 |

**curl 例**:

```bash
curl http://localhost:8100/status
```

---

### 2.3.1 GET /debug/pty

waiting_detection が評価している仮想ターミナル画面を取得するデバッグ用エンドポイントです（[#572](https://github.com/s-hiraoku/synapse-a2a/issues/572)）。コントローラ内の `PtyRenderer` が保持している現在の画面バッファ（pyte ベース、既定 120x40）をそのまま JSON として返します。

**リクエスト**:

```http
GET /debug/pty HTTP/1.1
Host: localhost:8100
```

**レスポンス**:

```json
{
  "display": ["行0", "行1", "..."],
  "cursor": {"x": 12, "y": 3},
  "alt_screen": false,
  "columns": 120,
  "rows": 40
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `display` | string[] | レンダリング後の画面テキスト（行単位） |
| `cursor` | object | 現在のカーソル位置 |
| `alt_screen` | bool | alt-screen buffer (`\x1b[?1049h`) 中なら true |
| `columns` | int | 仮想ターミナルの列数 |
| `rows` | int | 仮想ターミナルの行数 |

コントローラまたはレンダラーが存在しない場合は `503 Service Unavailable` を返します。

**curl 例**:

```bash
# waiting_detection regex が何を見ているかを親エージェントから確認
curl http://localhost:8126/debug/pty | jq .display
```

---

### 2.3.2 GET /debug/waiting

WAITING 検知の試行履歴（ring buffer）と aggregates を返すデバッグ用エンドポイントです（Phase 1 観測レイヤ、v0.28.1）。`IdleDetector` が保持している最近の試行ごとに `path_used` (renderer / strip_ansi), `renderer_on`, `pattern_matched`, `pattern_source` (primary / heuristic), `confidence`, `idle_gate_passed`, `new_data_hex_prefix`（raw 64 byte prefix）, `rendered_text_tail`（末尾 256 文字）を含みます。検知ロジック自体は Phase 1 では変更せず、Phase 2 の分析用データ源として使われます。

**リクエスト**:

```http
GET /debug/waiting HTTP/1.1
Host: localhost:8100
```

**レスポンス（抜粋）**:

```json
{
  "renderer_available": true,
  "attempts": [
    {
      "timestamp": 1745000000.123,
      "profile": "codex",
      "path_used": "renderer",
      "renderer_on": true,
      "pattern_matched": true,
      "pattern_source": "primary",
      "confidence": 1.0,
      "idle_gate_passed": true,
      "new_data_hex_prefix": "1b5b48...",
      "rendered_text_tail": "... Do you want to proceed? [Y/n]"
    }
  ]
}
```

`agent_id` / `agent_type` / `port` / `collected_at` などのメタデータと aggregates 集計は、サンプリングと集計を担当する `synapse waiting-debug collect` / `report` 側で付与・計算されます。生のエンドポイントは「コントローラが直接観測した試行リスト」だけを返します。

コントローラが存在しない、または `waiting_debug_snapshot` を公開していない pre-0.28.0 のレガシーバイナリでは `503 Service Unavailable` を返します。`renderer_available: false` 単独では 503 にはなりません（その場合は `renderer_available: false` のまま 200 を返し、`attempts` には strip_ansi パスで観測した試行が記録されています）。

**curl 例**:

```bash
# 親エージェントから WAITING 検知の観測履歴を取得
curl http://localhost:8126/debug/waiting | jq '.attempts'

# CLI から pretty-print
synapse status synapse-codex-8123 --debug-waiting
```

複数エージェントを長期サンプリングする場合は `synapse waiting-debug collect` / `report`（Phase 1.5 collection pipeline、詳細は [`docs/phase15-collection.md`](../docs/phase15-collection.md)）を使って JSONL に蓄積してから aggregates レポートを作れます（profile / pattern_source / path_used / confidence の集計は report 側で行います）。

---

### 2.3.3 POST /pty/write

エージェントが TUI ダイアログ（codex CLI の編集確認、モデル選択ピッカー、レート制限ダイアログなど）でスタックし、通常の A2A メッセージでは答えられないときに、親側からプログラム的に PTY へ生バイトを書き込むための escape hatch です（[#695](https://github.com/s-hiraoku/synapse-a2a/issues/695)、Refs [#694](https://github.com/s-hiraoku/synapse-a2a/issues/694)）。CLI ラッパーは [`synapse send-keys`](#1151-synapse-send-keys)。

セキュリティ: `require_auth` で保護されており、`/tasks/{id}/cancel` や `/tasks/{id}/permission/approve` と同じトラストモデルです。

**リクエスト**:

```http
POST /pty/write HTTP/1.1
Host: localhost:8100
Content-Type: application/json

{
  "data": "y\r",
  "submit_seq": null
}
```

| フィールド | 型 | 必須 | 説明 |
|-----------|-----|------|------|
| `data` | string | Yes | PTY に書き込む文字列。制御文字はあらかじめデコード済みであること（CLI 側 `synapse send-keys` がデフォルトで `unicode_escape` 展開する） |
| `submit_seq` | string \| null | No | 末尾に追加の submit シーケンスを書き込みたい場合に指定（例: `"\r"`） |

**レスポンス**:

```json
{
  "ok": true,
  "bytes_written": 2,
  "submit_seq_sent": false
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `ok` | bool | コントローラの `write()` が成功したか |
| `bytes_written` | int | `data` の UTF-8 バイト数（`submit_seq` は含まない） |
| `submit_seq_sent` | bool | `submit_seq` が指定されていたか |

コントローラが存在しない場合は `503 Service Unavailable`、`data` が string でない場合は `400 Bad Request` を返します。

---

### 2.4 Google A2A 互換エンドポイント

#### GET /.well-known/agent.json

エージェントの Agent Card を取得します。

**レスポンス**:

```json
{
  "name": "Synapse Claude",
  "description": "PTY-wrapped claude CLI agent with A2A communication",
  "url": "http://localhost:8100",
  "version": "1.0.0",
  "capabilities": {
    "streaming": false,
    "pushNotifications": false,
    "multiTurn": true
  },
  "skills": [
    {
      "id": "chat",
      "name": "Chat",
      "description": "Send messages to the CLI agent"
    }
  ],
  "extensions": {
    "synapse": {
      "pty_wrapped": true,
      "priority_interrupt": true
    }
  }
}
```

#### POST /tasks/send

Task ベースでメッセージを送信します。

**リクエスト**:

```json
{
  "message": {
    "role": "user",
    "parts": [
      {"type": "text", "text": "Hello!"}
    ]
  },
  "context_id": "optional-context-id"
}
```

**レスポンス**:

```json
{
  "task": {
    "id": "task-uuid",
    "status": "working",
    "message": {...},
    "artifacts": [],
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

---

### 2.5 外部エージェント管理 API

#### POST /external/discover

外部 Google A2A エージェントを発見して登録します。

**リクエスト**:

```json
{
  "url": "http://external-agent:9000",
  "alias": "myagent"
}
```

**レスポンス**:

```json
{
  "name": "External Agent",
  "alias": "myagent",
  "url": "http://external-agent:9000",
  "description": "An external A2A agent",
  "capabilities": {"streaming": false, "multiTurn": true},
  "skills": [{"id": "chat", "name": "Chat", "description": "..."}],
  "added_at": "2024-01-15T10:00:00Z",
  "last_seen": null
}
```

**curl 例**:

```bash
curl -X POST http://localhost:8100/external/discover \
  -H "Content-Type: application/json" \
  -d '{"url": "http://other-agent:9000", "alias": "other"}'
```

#### GET /external/agents

登録済み外部エージェント一覧を取得します。

**レスポンス**:

```json
[
  {
    "name": "External Agent",
    "alias": "myagent",
    "url": "http://external-agent:9000",
    "description": "...",
    "last_seen": "2024-01-15T10:30:00Z"
  }
]
```

#### GET /external/agents/{alias}

特定の外部エージェント情報を取得します。

#### DELETE /external/agents/{alias}

外部エージェントを削除します。

**レスポンス**:

```json
{"status": "removed", "alias": "myagent"}
```

#### POST /external/agents/{alias}/send

外部エージェントにメッセージを送信します。

**リクエスト**:

```json
{
  "message": "Hello external agent!",
  "wait_for_completion": true,
  "timeout": 60
}
```

**レスポンス**:

```json
{
  "id": "task-uuid",
  "status": "completed",
  "artifacts": [
    {"type": "text", "data": "Response from external agent"}
  ]
}
```

---

## 3. @Agent 記法リファレンス

### 3.1 構文

```
@<agent_name> <message>
```

**正規表現パターン**:

```regex
^@(\w+(-\d+)?)\s+(.+)$
```

### 3.2 パターン

| 構文 | 説明 |
|------|------|
| `@agent message` | メッセージ送信（デフォルトで応答待ち） |
| `@agent-port message` | 特定ポートのエージェントに送信 |

> **Note**: レスポンスを待たずに送信したい場合は、`synapse send --silent` を使用してください。`--silent` では完了通知を待ちませんが、受信側完了時に sender 側 history のステータスは best-effort で更新されます。

### 3.3 例

```text
# 通常送信（レスポンスを待つ）
@codex 設計をレビューして
@gemini このコードを最適化して

# 特定のインスタンスに送信
@claude-8100 このコードをレビューして
@codex-8120 このファイルを修正して

# クォート付き
@gemini "複雑な メッセージ"
@claude '複雑な メッセージ'
```

> **Note**: レスポンスを待たない送信には `synapse send --silent` を使用してください:
> ```bash
> synapse send codex "バックグラウンドで処理して" --silent
> ```

### 3.4 フィードバック表示

| 表示 | 意味 |
|------|------|
| `[→ agent (local)]` | ローカルエージェントへ送信成功（緑） |
| `[→ agent (ext)]` | 外部エージェントへ送信成功（マゼンタ） |
| `[← agent]` | レスポンス受信（シアン） |
| `[✗ agent not found]` | エージェント未検出（赤） |

### 3.5 外部エージェントへの送信

`@Agent` 記法は外部 Google A2A エージェントにも対応しています。

```text
# ローカルエージェント（~/.a2a/registry/ で管理）
@codex コードをレビューして

# 外部エージェント（~/.a2a/external/ で管理）
@myagent タスクを処理して
```

外部エージェントは事前に `synapse external add` で登録しておく必要があります。

---

## 4. Registry リファレンス

### 4.1 ディレクトリ構造

```
~/.a2a/
├── registry/           # ローカルエージェント（実行中）
│   ├── <agent_id_1>.json
│   ├── <agent_id_2>.json
│   └── <agent_id_3>.json
└── external/           # 外部エージェント（永続的）
    ├── <alias_1>.json
    └── <alias_2>.json
```

### 4.2 Registry ファイル形式

```json
{
  "agent_id": "abc123def456...",
  "agent_type": "claude",
  "port": 8100,
  "status": "READY",
  "pid": 12345,
  "working_dir": "/path/to/project",
  "endpoint": "http://localhost:8100"
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `agent_id` | string | エージェント ID（SHA256 ハッシュ） |
| `agent_type` | string | プロファイル名 |
| `port` | int | HTTP サーバーポート |
| `status` | string | 現在の状態 |
| `pid` | int | プロセス ID |
| `working_dir` | string | 作業ディレクトリ |
| `endpoint` | string | HTTP エンドポイント URL |

### 4.3 外部エージェント Registry ファイル形式

```json
{
  "name": "External Agent",
  "url": "http://external-agent:9000",
  "description": "An external A2A agent",
  "capabilities": {
    "streaming": false,
    "multiTurn": true
  },
  "skills": [
    {"id": "chat", "name": "Chat", "description": "..."}
  ],
  "added_at": "2024-01-15T10:00:00Z",
  "last_seen": "2024-01-15T10:30:00Z",
  "alias": "myagent"
}
```

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `name` | string | エージェント名（Agent Card から取得） |
| `url` | string | エージェントの URL |
| `description` | string | 説明 |
| `capabilities` | object | エージェントの機能 |
| `skills` | array | 利用可能なスキル |
| `added_at` | string | 登録日時（ISO 8601） |
| `last_seen` | string | 最終通信日時 |
| `alias` | string | ショートネーム（@alias で使用） |

### 4.4 Agent ID の生成

```python
raw_key = f"{hostname}|{working_dir}|{agent_type}"
agent_id = hashlib.sha256(raw_key.encode()).hexdigest()
```

---

## 5. プロファイル YAML リファレンス

### 5.1 スキーマ

```yaml
# 必須フィールド
command: string      # 起動する CLI コマンド
idle_regex: string   # IDLE 状態検出の正規表現

# オプションフィールド
args: array          # コマンドライン引数（未使用）
submit_sequence: string  # 送信キーシーケンス（デフォルト: "\n"）
env: object          # 環境変数
```

### 5.2 フィールド詳細

| フィールド | 型 | 必須 | デフォルト | 説明 |
|-----------|-----|------|-----------|------|
| `command` | string | Yes | - | CLI コマンド |
| `idle_regex` | string | Yes | - | IDLE 検出パターン |
| `args` | array | No | `[]` | 追加引数 |
| `submit_sequence` | string | No | `\n` | 送信シーケンス |
| `env` | object | No | `{}` | 環境変数 |

### 5.3 submit_sequence の値

| 値 | コード | 用途 |
|----|--------|------|
| `\n` | LF (0x0a) | readline 系 CLI |
| `\r` | CR (0x0d) | Ink/TUI 系 CLI |

### 5.4 例

**claude.yaml**:

```yaml
command: "claude"
args: []
idle_regex: "> $"
submit_sequence: "\r"
env:
  TERM: "xterm-256color"
```

**dummy.yaml**:

```yaml
command: "python3 -u dummy_agent.py"
idle_regex: "> $"
submit_sequence: "\n"
env:
  PYTHONUNBUFFERED: "1"
```

---

## 6. ファイルパス一覧

| パス | 説明 |
|------|------|
| `~/.a2a/registry/` | ローカルエージェント Registry |
| `~/.a2a/external/` | 外部エージェント Registry |
| `~/.synapse/logs/` | ログディレクトリ |
| `~/.synapse/logs/<profile>.log` | エージェントログ |
| `~/.synapse/logs/shell.log` | Shell (@Agent routing) ログ |
| `~/.synapse/skills/` | 中央スキルストア |
| `~/.synapse/history/history.db` | タスク履歴データベース |
| `synapse/profiles/*.yaml` | プロファイル定義 |
| `synapse/paths.py` | パス管理（環境変数オーバーライド対応） |

---

## 7. 環境変数

### 7.1 システム環境変数

| 変数 | 説明 |
|------|------|
| `SYNAPSE_PROFILE` | デフォルトプロファイル（サーバーモード用） |
| `SYNAPSE_PORT` | デフォルトポート（サーバーモード用） |
| `SYNAPSE_REGISTRY_DIR` | ローカル Registry ディレクトリのパス（デフォルト: `~/.a2a/registry`） |
| `SYNAPSE_EXTERNAL_REGISTRY_DIR` | 外部エージェント Registry ディレクトリのパス（デフォルト: `~/.a2a/external`） |
| `SYNAPSE_REPLY_TARGET_DIR` | リプライターゲット永続化ディレクトリのパス（デフォルト: `~/.a2a/reply`） |
| `SYNAPSE_HISTORY_DB_PATH` | 履歴データベースのパス（デフォルト: `~/.synapse/history/history.db`） |
| `SYNAPSE_SKILLS_DIR` | 中央スキルストアのパス（デフォルト: `~/.synapse/skills`） |

### 7.2 推奨プロファイル環境変数

| 変数 | 推奨値 | 説明 |
|------|--------|------|
| `TERM` | `xterm-256color` | ターミナルタイプ |
| `PYTHONUNBUFFERED` | `1` | Python 出力バッファリング無効化 |
| `LANG` | `ja_JP.UTF-8` | ロケール設定 |
| `LC_ALL` | `ja_JP.UTF-8` | ロケール設定 |

---

## 8. コード参照

### 8.1 主要ファイル

| ファイル | 行数 | 説明 |
|---------|------|------|
| `synapse/cli.py` | ~460 | CLI エントリポイント |
| `synapse/controller.py` | ~245 | TerminalController |
| `synapse/shell.py` | ~190 | Interactive shell with @Agent routing |
| `synapse/server.py` | ~150 | FastAPI サーバー |
| `synapse/registry.py` | ~55 | AgentRegistry |
| `synapse/a2a_compat.py` | ~570 | Google A2A 互換レイヤー |
| `synapse/a2a_client.py` | ~330 | 外部 A2A エージェントクライアント |
| `synapse/token_parser.py` | ~40 | トークン/コスト追跡（TokenUsage + parse_tokens レジストリ） |
| `synapse/skills.py` | ~870 | スキル発見・管理・デプロイ |
| `synapse/commands/skill_manager.py` | ~920 | スキル管理 TUI / CLI |
| `synapse/tools/a2a.py` | ~75 | A2A CLI ツール |

### 8.2 クラス図

```mermaid
classDiagram
    class TerminalController {
        -command: str
        -idle_regex: Pattern
        -master_fd: int
        -output_buffer: bytes
        -status: str
        +start()
        +stop()
        +write(data, submit_seq)
        +interrupt()
        +get_context()
        +run_interactive()
    }

    class InputRouter {
        -registry: AgentRegistry
        -a2a_client: A2AClient
        -line_buffer: str
        +process_char(char)
        +send_to_agent(name, message)
        +_send_to_external_agent(agent, message)
        +get_feedback_message(agent, success)
    }

    class AgentRegistry {
        -registry_dir: Path
        +get_agent_id(agent_type, working_dir)
        +register(agent_id, agent_type, port, status)
        +unregister(agent_id)
        +list_agents()
    }

    class ExternalAgentRegistry {
        -registry_dir: Path
        -_cache: Dict
        +add(agent)
        +remove(alias)
        +get(alias)
        +list_agents()
    }

    class A2AClient {
        -registry: ExternalAgentRegistry
        +discover(url, alias)
        +send_message(alias, message)
        +get_task(alias, task_id)
        +list_agents()
    }

    class FastAPIServer {
        -controller: TerminalController
        -registry: AgentRegistry
        +POST /tasks/send
        +POST /tasks/send-priority
        +GET /status
        +POST /external/discover
    }

    FastAPIServer --> TerminalController
    FastAPIServer --> AgentRegistry
    FastAPIServer --> A2AClient
    InputRouter --> AgentRegistry
    InputRouter --> A2AClient
    A2AClient --> ExternalAgentRegistry
```

---

## 関連ドキュメント

- [architecture.md](architecture.md) - 内部アーキテクチャ
- [profiles.md](profiles.md) - プロファイル設定
- [usage.md](usage.md) - 使い方詳細
