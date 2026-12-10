---
name: molecular-blender
description: 微小管・キネシン滑走系や DNA の縮尺付き研究図、Blender 部品、滑走動画、複数の縮尺をつなぐ音声付き解説動画を作る。PDB 実験構造と AlphaFold DB の予測を検索・取得し、鎖の選択、ColabFold 予測、ペプチド配座の生成、nm 単位の表面化を行う。
license: MIT
compatibility: "Needs uv and curl for coordinate processing, the Blender CLI (tested with Blender 5.3) for assets and rendering, ffmpeg for video examples, and network access to RCSB PDB and AlphaFold DB."
---

目的の図で何を示すかを先に決める。微小管への結合面には結合相手を含む構造、特定コンストラクトの折り畳みにはその配列、説明用の DNA リンカーには指定塩基対数を使う。公開座標、別アイソフォームの鋳型、理想配座、手で付けた運動を図の説明に明記する。

このファイルを実際に読み込んだディレクトリの絶対パスを `SKILL_DIR` に設定する。コマンドは結果を置く作業ディレクトリから実行する。座標処理には uv と curl、部品の保存と描画には Blender CLI が必要。映像の例は ffmpeg を使う。

## 実寸と実世界との差

指定がなければ全分子について、対象の配列・鎖・結合状態に合う構造と物理寸法を使う。静的な形を特定できない領域では根拠のあるモデル・配座範囲を選び、図注に残す。実世界との差が解釈を変える場合は、依頼に明記されていなくても早い試写で取り入れる方法と得失を提案する。[分子・界面・運動の判断基準](references/realism.md)

## 解説動画の制作を始めるとき

複数カットをつなぐ動画や、ナレーション・字幕・実験映像を組み合わせる作品では、最初に Remotion の公式スキルを用意する。利用中のエージェントに `remotion-best-practices`（ACM 環境では `remotion` の場合もある）があれば、その `SKILL.md` を読む。未導入なら、動画の作業ディレクトリで次を実行し、利用するエージェントを選んでからインストールされた `SKILL.md` を読む。[Remotion 公式の導入手順](https://www.remotion.dev/docs/agents/skills)

```sh
bunx skills add remotion-dev/skills --skill remotion-best-practices
```

分子の形状・動き・縮尺は Blender で作る。書き出したカットと実験映像を Remotion のタイムラインに配置し、字幕・ナレーション音源・BGM を映像に合わせる。既存の Remotion プロジェクトを使うか、初回はスキルの案内に従って作成する。Remotion Studio でタイミングを試写してから本編を書き出す。単一カットの滑走確認には下記の Blender と FFmpeg の手順を使える。

ナレーションや縮尺の切替がある動画では、早い段階で「どこを拡大し、何が動いたか」を見て聞いて判断できる短い試写を渡す。音声の利用条件、拡大中の目印、部分修正後の注釈、配布版の確認には[動画制作の手順](references/production.md)を使う。

## 個別の構造から Blender 部品を作る

[構造の取得・予測・Blender 部品化](references/structures.md) を参照。検索、実験構造の鎖・残基の指定、AlphaFold DB からの取得、ローカル ColabFold と理想ペプチドの生成、実寸の検査、個別アセットのスケールバー付き透過 PNG と編集用シーンの保存を扱う。出力の .blend は File → Append → Object から読み込める。原子座標から作った部品は元の座標系を保持する。1 Blender 単位は 1 nm。

## 滑走系と DNA のテンプレートを作る

キネシンの滑走には、9L7M の頭部と 9PMB の重鎖 A/B（残基 338–560）から作る既定の改訂モデルを使う。動く3個のモーターは両頭に 9L7M 鎖 K を使い、位相をずらして歩く。静止二頭結合部品は後頭に 4HNA、前頭に 9L7M を使う。これらは KIF5C 用の同族 KIF5B 鋳型。ガラス側の固定は BSA（4F5S）、アビジン系の核（2AVI）、ビオチン、AviTag の例。分子の表面は構造座標に基づき、固定姿勢、柔軟なタグ、歩行軌道と速度は作図上の仮定。3J8Y は微小管格子に、1BNA は DNA に使う。[9L7M](https://www.rcsb.org/structure/9L7M)・[9PMB](https://www.rcsb.org/structure/9PMB)・[4HNA](https://www.rcsb.org/structure/4HNA)

以前の `Gliding.blend` に `Stalk • schematic helix` や `Head 1 • 3J8Y K` があれば旧版。改訂版の動画を依頼されたら、新しい出力先に再生成して保存済みシーンを検査する。以下の `surfaces.py` は不足している公開座標を RCSB から取得し、固定分子には biological assembly 1 を使う。すでに同じ入力があれば再利用する。

```sh
script="$SKILL_DIR/scripts"
export MOLECULE_OUTPUT="$PWD/figures"
export MOLECULE_DATA="$PWD/template-input"
uv run "$script/surfaces.py"
blender -b --factory-startup -Y --python-exit-code 1 -P "$script/build.py"
blender -b --factory-startup -Y "$MOLECULE_OUTPUT/Gliding.blend" --python-exit-code 1 -P "$script/verify_walking.py" -- --all-driving-demo
```

`Gliding.blend` に全景から接写へ移る滑走系と固定の「Motor contact」カメラ、`DNA.blend` に実験座標の二重鎖ができる。以下は長さだけを指定する例。糖・リン酸・塩基を含む重原子の座標から二重鎖と架橋を生成する。局所 +X が軸で、モデルのライズは約0.338 nm、1回転10.5 bp。配列と鎖の切れ目が既知の場合は下の三本鎖の例を使う。

```sh
export DNA_BP=42
blender -b --factory-startup -Y --python-exit-code 1 -P "$script/duplex.py"
blender -b --factory-startup -Y --python-exit-code 1 -P "$script/bridge.py"
```

三本鎖の例では、1本のリンカーが16 ntと15 ntの受容鎖に結合する。上記と同じ `script` と出力先で次を実行すると、`Nicked-16-31bp.blend` と `Nicked-DNA-bridge.blend` が生成される。結合後の局所配置と二つの5′接続を示すモデル。[鎖と寸法の定義](references/realism.md)

```sh
(
  export DNA_BP=31 DNA_SEQUENCE=TTTTTTTTTTTTTTTTTTGTTGTTGTTGTTG DNA_NICK_AFTER=16
  blender -b --factory-startup -Y --python-exit-code 1 -P "$script/duplex.py"
  blender -b --factory-startup -Y --python-exit-code 1 -P "$script/bridge.py"
)
```

保存したDNA部品は `blender -b "$MOLECULE_OUTPUT/Nicked-16-31bp.blend" --python-exit-code 1 -P "$script/verify_dna.py"` で再読込し、各鎖の座標・半径・固定端を検証する。`DNA.blend` も同じ検査で元の1BNAと原子間距離を照合できる。

## 研究発表用に書き出す

```sh
blender -b --factory-startup -Y "$MOLECULE_OUTPUT/Gliding.blend" --python-exit-code 1 -P "$script/render.py" -- "$MOLECULE_OUTPUT/contact.png" --camera 'Motor contact' --frame 49 --width 2560
```

連番は空のディレクトリに `--frames` を指定して描画する。既定は 1〜216 フレーム（24 fps、9 秒）。接写で歩行を見るときはモーターの足場を固定し、微小管が頭部の歩行と逆向きに進むことを確認する。既定の解説カットは、3個すべてが駆動中の例。`--all-driving-demo` はこのカットの構図を検査する。駆動・抵抗が混在する姿勢に編集した場合はこのオプションを外し、固定点・頭部の歩行・リンカー長などを検査する。フレーム数と表示速度はアニメーション設定。

```sh
blender -b --factory-startup -Y "$MOLECULE_OUTPUT/Gliding.blend" --python-exit-code 1 -P "$script/render.py" -- "$MOLECULE_OUTPUT/frames/glide_" --frames --width 1280 --samples 12
ffmpeg -framerate 24 -start_number 1 -i "$MOLECULE_OUTPUT/frames/glide_%04d.png" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$MOLECULE_OUTPUT/gliding.mp4"
```

平行投影で横幅 W px、カメラの Ortho Scale が S nm なら、長さ L nm のスケールバーは W×L/S px。トリミング前の横幅を使う。

## 納品時にスキルの改善を提案する

[知見の採録基準](references/production.md)に従って既存の該当節を更新する案をまとめる。図や動画が完成したら、成果物と検証結果を渡す際に、制作中の修正依頼・手戻りを振り返る。他の利用者にも役立つ改善点があれば、「何を直したか」「スキルのどこを変えると次回の手戻りが減るか」を具体的に伝え、[公開リポジトリ](https://github.com/yama662607/molecular-blender)に改善PRを出すことを提案する。たとえば色の修正が続いた場合は、今回の配色を既定にするかは利用者に委ね、照明を当てた代表フレームで配色を早めに選べる手順を候補にする。

利用者がPR作成を希望したら、合意した改善を反映し、再現例または検証結果を添えて提出する。公開する例には公開可能な素材を使う。共通化できる点が見当たらない場合は、その旨を簡潔に伝える。
