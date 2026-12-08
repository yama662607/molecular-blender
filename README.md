# molecular-blender

微小管・キネシン滑走系や DNA の、縮尺付きの研究図・Blender 部品・滑走動画をコーディングエージェントに作らせるためのスキルです。PDB の実験構造と AlphaFold DB の予測を検索・取得し、鎖の選択、ColabFold による予測、ペプチド配座の生成、nm 単位の表面化までを扱います。1 Blender 単位は 1 nm です。

An agent skill for scaled structural figures, Blender assets, and gliding animations of microtubule–kinesin systems and DNA, built from PDB and AlphaFold DB structures.

## 前提

- 座標処理: `uv` と `curl`
- 部品の保存と描画: Blender CLI（スクリプトは Blender 5.3 で確認）
- 動画の例: `ffmpeg`

## インストール

```bash
# skills CLI（Claude Code / Codex / Antigravity などに一度に入る）
npx skills add yama662607/molecular-blender -g -a claude-code -a codex -a antigravity
```

```
# Claude Code のプラグインとして
/plugin marketplace add yama662607/molecular-blender
/plugin install molecular-blender@molecular-blender
```

```bash
# agent-config-manager (acm) を使っている場合
acm skill install https://github.com/yama662607/molecular-blender/tree/main/skills/molecular-blender
```

更新は `acm skill outdated molecular-blender` で確かめ、`acm skill update molecular-blender` で取り込みます。

## 構成

```
skills/molecular-blender/
  SKILL.md        作業の流れ
  references/     構造の取得・予測・Blender 部品化
  scripts/        座標処理（uv run）と Blender 用スクリプト
```

変更履歴は [CHANGELOG.md](CHANGELOG.md) にあります。ライセンスは MIT です。取得した構造データは、PDB と AlphaFold DB それぞれの利用条件に従ってください。

これまでは [yama662607/agent-tools](https://github.com/yama662607/agent-tools) で公開していました。履歴はこのリポジトリに引き継いでいます。
