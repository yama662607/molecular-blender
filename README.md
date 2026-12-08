# molecular-blender

[English](README.en.md)

微小管・キネシン滑走系や DNA の、縮尺付きの研究図・Blender 部品・滑走動画をコーディングエージェントに作らせるためのスキルです。PDB の実験構造と AlphaFold DB の予測を検索・取得し、鎖の選択、ColabFold による予測、ペプチド配座の生成、nm 単位の表面化までを扱います。1 Blender 単位は 1 nm です。

任意配列のDNAはOpen Babelで生成する（初回に `uv` が依存パッケージを取得）。観測構造1BNA、理想二重鎖、2本の受容鎖を含む架橋の選び方と、実寸・運動・界面の仮定は[分子表現の判断基準](skills/molecular-blender/references/realism.md)を参照。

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
# Codex のプラグインとして
codex plugin marketplace add https://github.com/yama662607/molecular-blender
codex plugin add molecular-blender@molecular-blender

# Antigravity のプラグインとして
agy plugin install https://github.com/yama662607/molecular-blender

# Grok のプラグインとして（--trust はこのプラグインを信頼して入れる指定）
grok plugin install https://github.com/yama662607/molecular-blender --trust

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
