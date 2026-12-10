# Changelog

## 0.2.1 — 2026-12-10

- 3個のキネシンがすべて駆動中の解説カットを追加条件付きで検査できるようにした（`verify_walking.py -- --all-driving-demo`）。ストークの向きを調整し、基板側末端の首に対する滑走方向の最小変位はそれぞれ 8.5 / 10.1 / 6.4 nm。
- 駆動と抵抗が混在する場合の姿勢、残基範囲に応じたドメインの選択、分子間の動きの相関、表面 DNA 密度と担体の官能基量の区別を制作時の判断項目に加えた。
- `production.md` に、コンストラクト・DNA の長さ・標識密度を最初の試写の前に確認する手順を追加した。

## 0.2.0 — 2026-12-09

- DNAの既定表示を重原子の空間充填モデルに変更。実験座標1BNAと、配列・鎖の切れ目・5′末端を指定できる理想B型を用意した。
- 実寸・環境・運動の仮定を確認する手順、短い音声付き試写、修正箇所別の再生成、納品後の知見の統合と改善PRの提案を追加した。

## 0.1.1 — 2026-12-08

- Codex（`.codex-plugin/`、`.agents/plugins/marketplace.json`）と Antigravity（`.antigravity-plugin/`）のプラグイン定義を追加した。Grok は `.claude-plugin/` をそのまま読む。
- `SKILL.md` に Agent Skills 仕様の `license` と `compatibility` を追加した。
- 英語の README（`README.en.md`）を追加した。

## 0.1.0 — 2026-12-08

- `yama662607/agent-tools` から独立したリポジトリに移した。スキルの中身は移行前と同じ。
- `skills` CLI、Claude Code のプラグイン、acm で入れられるように、`.claude-plugin/` を追加した。
